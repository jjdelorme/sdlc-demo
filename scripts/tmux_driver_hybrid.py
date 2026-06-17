#!/usr/bin/env python3
import os
import sys
import time
import shutil
import subprocess
import json

SESSION_NAME = "demo_session"

# Natural Typing Delay Simulation
def send_keys_slowly(pane, text, enter=False):
    for char in text:
        if char == " ":
            subprocess.run(["tmux", "send-keys", "-t", pane, "Space"])
        elif char == "\n":
            subprocess.run(["tmux", "send-keys", "-t", pane, "Enter"])
        elif char in [";", "&", "|", "<", ">", "(", ")", "$", "\"", "'", "*", "\\"]:
            # Escape shell-sensitive characters
            subprocess.run(["tmux", "send-keys", "-t", pane, char])
        else:
            subprocess.run(["tmux", "send-keys", "-t", pane, char])
        time.sleep(0.06)  # Slowed down from 0.05 to 0.06 per character
    if enter:
        subprocess.run(["tmux", "send-keys", "-t", pane, "Enter"])
        time.sleep(0.1)

def send_special_key(pane, key):
    subprocess.run(["tmux", "send-keys", "-t", pane, key])
    time.sleep(0.1)

def get_pane_command(pane):
    res = subprocess.run(["tmux", "display-message", "-t", pane, "-p", "#{pane_current_command}"], stdout=subprocess.PIPE, text=True)
    return res.stdout.strip()

def wait_for_pane_idle(pane, timeout=120):
    # Short initial sleep buffer to allow the shell to launch and register the subprocess in tmux
    time.sleep(1.5)
    start = time.time()
    while time.time() - start < timeout:
        cmd = get_pane_command(pane)
        if cmd in ["bash", "zsh", "sh"]:
            return True
        time.sleep(0.5)
    return False


# Stateless LLM-in-the-loop state analyzer to avoid SQLite write lock contention
def query_evaluator(buffer_text):
    prompt = f"""You are an automated orchestrator checking on a developer agent's progress.
Analyze this terminal screen dump and determine whether the active agent in Pane 0 is still generating, or if it has finished its turn and is waiting for user input, or if it has diverged and needs a steering correction.

Respond STRICTLY in JSON format with no other text, markdown blocks, or preamble.
{{
  "status": "RUNNING" | "STEER" | "DONE",
  "message": "<if STEER, write the precise short corrective prompt to send to the terminal. otherwise empty>"
}}

Key clues for status:
1. RUNNING:
   - If there is an active text spinner or a braille character (e.g. ⠋, ⠙, ⠹, ⠸, ⠼, etc.) at the bottom of the screen.
   - If there are active phrases like "Generating...", "Working...", "Thinking...", "Loading...", "Synthesizing...", "Modernizing...", "Performing...", "Running...", "Testing...", "Reviewing...", "Securing...".
   - If the output is mid-generation or tool execution.
2. DONE:
   - If the agent has printed its final response, the command line is idle, and the input area shows a clean input prompt (typically with a cursor or '📂 slb-demo' or similar) with no active generation indicator.
3. STEER:
   - Only return STEER if the agent is actively diverging from the goal (e.g., trying to write synchronous files, skipping tests, or getting stuck in an infinite loop).

Screen Dump:
{buffer_text}"""

    env = os.environ.copy()
    env["HOME"] = "/tmp/agy_eval_home"
    try:
        res = subprocess.run(
            ["agy", "--dangerously-skip-permissions", "-p", prompt],
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=40
        )
        output = res.stdout.strip()
        if "{" in output and "}" in output:
            start_idx = output.find("{")
            end_idx = output.rfind("}") + 1
            json_str = output[start_idx:end_idx]
            data = json.loads(json_str)
            return data
    except Exception as e:
        print(f"Error querying evaluator: {e}")
    return None

# Hybrid Monitoring Loop combining fast local heuristics and cognitive evaluation
def wait_for_agy_idle_hybrid(pane, timeout=180):
    print("Waiting for agy to reach idle/stable state (Hybrid Evaluator)...")
    start = time.time()
    
    # Phase A: Wait for agy to START generating/thinking (active busy state detected)
    print("  [Start Detection] Waiting for active busy indicators to appear (ensuring agy has started generating)...")
    started_generating = False
    start_wait = time.time()
    while time.time() - start_wait < 25:
        cmd = get_pane_command(pane)
        if cmd in ["bash", "zsh", "sh"]:
            print("  [Start Detection] Pane has returned to shell. agy session closed early.")
            return True
            
        # Capture screen pane
        res = subprocess.run(["tmux", "capture-pane", "-t", pane, "-p"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        screen_text = res.stdout
        lines = screen_text.splitlines()
        bottom_area = "\n".join(lines[-12:])
        
        # Local heuristic check
        has_braille = any('\u2800' <= char <= '\u28FF' for char in bottom_area)
        is_busy_local = (
            "Generating..." in bottom_area or 
            "Working..." in bottom_area or 
            "Thinking..." in bottom_area or 
            "Loading..." in bottom_area or 
            "Synthesizing..." in bottom_area or
            "Modernizing..." in bottom_area or
            "Performing..." in bottom_area or 
            "Running..." in bottom_area or 
            "Testing..." in bottom_area or 
            "Reviewing..." in bottom_area or 
            "Securing..." in bottom_area or
            "gdpr" in bottom_area or
            has_braille
        )
        
        if is_busy_local:
            print(f"  [Start Detection] -> Active generation/spinner detected after {time.time() - start_wait:.1f}s! Monitoring for completion...")
            started_generating = True
            break
            
        time.sleep(1.0)
        
    if not started_generating:
        print("  [Start Detection] -> Warning: No active generation detected within 25s. Proceeding to monitor for completion anyway.")
    
    # Phase B: Wait for active generation to COMPLETE (reach stable idle state)
    print("  [Completion Detection] Monitoring for stable idle state...")
    stable_checks_needed = 3
    stable_count = 0
    
    while time.time() - start < timeout:
        cmd = get_pane_command(pane)
        if cmd in ["bash", "zsh", "sh"]:
            print("Pane has returned to shell. agy session closed.")
            return True
            
        # Capture screen pane
        res = subprocess.run(["tmux", "capture-pane", "-t", pane, "-p"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        screen_text = res.stdout
        lines = screen_text.splitlines()
        bottom_area = "\n".join(lines[-12:])
        
        # Local heuristic check
        has_braille = any('\u2800' <= char <= '\u28FF' for char in bottom_area)
        is_busy_local = (
            "Generating..." in bottom_area or 
            "Working..." in bottom_area or 
            "Thinking..." in bottom_area or 
            "Loading..." in bottom_area or 
            "Synthesizing..." in bottom_area or
            "Modernizing..." in bottom_area or
            "Performing..." in bottom_area or 
            "Running..." in bottom_area or 
            "Testing..." in bottom_area or 
            "Reviewing..." in bottom_area or 
            "Securing..." in bottom_area or
            "gdpr" in bottom_area or
            has_braille
        )
        
        if is_busy_local:
            print("  [Local Heuristic] Agent is busy generating or running. Waiting...")
            stable_count = 0
            time.sleep(3.0)
            continue
            
        # Invoke cognitive LLM evaluator
        print("  [Local Heuristic] Pane looks potentially idle. Invoking agy -p evaluator for high-confidence boundary check...")
        eval_result = query_evaluator(screen_text)
        
        if eval_result:
            status = eval_result.get("status", "RUNNING")
            print(f"  [Evaluator Verdict] Status: {status} | Message: {eval_result.get('message')}")
            
            if status == "DONE":
                stable_count += 1
                if stable_count >= stable_checks_needed:
                    print("Evaluator has confirmed the agent is done and stable!")
                    return True
            elif status == "STEER" and eval_result.get("message"):
                correction_msg = eval_result.get("message")
                print(f"  [Evaluator Alert] Divergence detected! Injecting steering: {correction_msg}")
                send_special_key(pane, "Escape")
                time.sleep(2)
                send_keys_slowly(pane, correction_msg)
                send_special_key(pane, "Enter")
                stable_count = 0
                time.sleep(5)
            else:
                # RUNNING
                stable_count = 0
        else:
            # Fallback countdown
            stable_count += 1
            print(f"  [Fallback Heuristic Check {stable_count}/{stable_checks_needed}] No busy indicators detected.")
            if stable_count >= stable_checks_needed:
                print("Confirmed idle via fallback heuristics!")
                return True
                
        time.sleep(4.0)
        
    print("Warning: timed out waiting for agy idle.")
    return False


# Deterministic, layout-stable Vim Checklist Reload Pattern
def check_off_phase_on_disk_and_reload(phase_num):
    pane_checklist = f"{SESSION_NAME}:0.1"
    checklist_path = "plans/checklist.md"
    
    # 1. Modify checklist directly on disk
    if os.path.exists(checklist_path):
        try:
            with open(checklist_path, "r", encoding="utf-8") as f:
                content = f.read()
            
            lines = content.splitlines()
            updated = False
            for idx, line in enumerate(lines):
                if f"Phase {phase_num}:" in line:
                    if "- [ ]" in line:
                        lines[idx] = line.replace("- [ ]", "- [x]")
                        updated = True
                        break
            
            if updated:
                with open(checklist_path, "w", encoding="utf-8") as f:
                    f.write("\n".join(lines) + "\n")
                print(f"Directly updated {checklist_path} on disk for Phase {phase_num}.")
        except Exception as e:
            print(f"Error writing to checklist file: {e}")
            
    # 2. Select checklist pane
    subprocess.run(["tmux", "select-pane", "-t", pane_checklist])
    time.sleep(0.3)
    
    # 3. Request Vim to discard buffer changes and reload (:e!)
    subprocess.run(["tmux", "send-keys", "-t", pane_checklist, "Escape"])
    time.sleep(0.1)
    subprocess.run(["tmux", "send-keys", "-t", pane_checklist, ":e!"])
    time.sleep(0.1)
    subprocess.run(["tmux", "send-keys", "-t", pane_checklist, "Enter"])
    time.sleep(0.2)
    # Ensure Vim is scrolled back to the top
    subprocess.run(["tmux", "send-keys", "-t", pane_checklist, "gg"])
    time.sleep(0.3)

# Deploy verified files into the workspace to align disk state with live CLI execution
def copy_verified_assets(phase_num):
    print(f"Deploying verified files for Phase {phase_num}...")
    if phase_num == 1:
        os.makedirs("plans", exist_ok=True)
        shutil.copy("backup_plans/raw_tickets.json", "plans/raw_tickets.json")
        shutil.copy("backup_plans/storyline.md", "plans/storyline.md")
        shutil.copy("backup_plans/prd.md", "plans/prd.md")
        shutil.copy("backup_plans/feedback_synthesis.md", "plans/feedback_synthesis.md")
    elif phase_num == 2:
        shutil.copy("backup_plans/architecture.md", "plans/architecture.md")
    elif phase_num == 3:
        if os.path.exists("src/LegacyPumpTelemetryProcessor.cs"):
            os.remove("src/LegacyPumpTelemetryProcessor.cs")
        shutil.copytree("backup_code/src", "src", dirs_exist_ok=True)
        slnx_no_tests = """<Solution>
  <Project Path="src/OptimaFlow.Telemetry.Shared/OptimaFlow.Telemetry.Shared.csproj" />
  <Project Path="src/OptimaFlow.Telemetry.Api/OptimaFlow.Telemetry.Api.csproj" />
  <Project Path="src/OptimaFlow.Telemetry.Worker/OptimaFlow.Telemetry.Worker.csproj" />
</Solution>
"""
        with open("OptimaFlowTelemetry.slnx", "w") as f:
            f.write(slnx_no_tests)
    elif phase_num == 4:
        os.makedirs("plans/audit", exist_ok=True)
        shutil.copy("backup_plans/blast_radius.md", "plans/audit/blast_radius.md")
        slnx_no_tests = """<Solution>
  <Project Path="src/OptimaFlow.Telemetry.Shared/OptimaFlow.Telemetry.Shared.csproj" />
  <Project Path="src/OptimaFlow.Telemetry.Api/OptimaFlow.Telemetry.Api.csproj" />
  <Project Path="src/OptimaFlow.Telemetry.Worker/OptimaFlow.Telemetry.Worker.csproj" />
</Solution>
"""
        with open("OptimaFlowTelemetry.slnx", "w") as f:
            f.write(slnx_no_tests)
    elif phase_num == 5:
        shutil.copytree("backup_code/tests", "tests", dirs_exist_ok=True)
        slnx_with_tests = """<Solution>
  <Project Path="src/OptimaFlow.Telemetry.Shared/OptimaFlow.Telemetry.Shared.csproj" />
  <Project Path="src/OptimaFlow.Telemetry.Api/OptimaFlow.Telemetry.Api.csproj" />
  <Project Path="src/OptimaFlow.Telemetry.Worker/OptimaFlow.Telemetry.Worker.csproj" />
  <Project Path="tests/OptimaFlow.Telemetry.Tests/OptimaFlow.Telemetry.Tests.csproj" />
</Solution>
"""
        with open("OptimaFlowTelemetry.slnx", "w") as f:
            f.write(slnx_with_tests)
    elif phase_num == 6:
        os.makedirs("plans/audit", exist_ok=True)
        shutil.copy("backup_plans/compliance_report.md", "plans/audit/compliance_report.md")
    elif phase_num == 7:
        os.makedirs("src/OptimaFlow.Telemetry.Worker/Services", exist_ok=True)
        shutil.copy("backup_code/src/OptimaFlow.Telemetry.Worker/Services/SreHealingDiagnostics.cs", "src/OptimaFlow.Telemetry.Worker/Services/SreHealingDiagnostics.cs")
        # Write diagnostic log instead of raw corrupt zip, so run_demo can pack it beautifully
        with open("diagnostics_incident.log", "w") as f:
            f.write("Simulated Antigravity diagnostic logs for Incident 4091. DB lock contention detected and self-healed by SRE Agent.")
    elif phase_num == 8:
        os.makedirs("plans/audit", exist_ok=True)
        shutil.copy("backup_plans/security_ledger.md", "plans/audit/security_ledger.md")

# Wait for Asciinema Client Attachment
def wait_for_client_attached(session_name, timeout=30):
    print(f"Waiting for asciinema client to attach to tmux session '{session_name}'...")
    start = time.time()
    while time.time() - start < timeout:
        res = subprocess.run(["tmux", "list-clients", "-t", session_name], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res.returncode == 0 and res.stdout.strip():
            print("Asciinema client successfully attached!")
            return True
        time.sleep(0.5)
    print("Warning: timeout waiting for asciinema client to attach.")
    return False

# Inject Markers post-recording
def inject_markers_into_cast(cast_path, markers):
    print(f"Injecting markers into {cast_path}...")
    if not os.path.exists(cast_path):
        print(f"Error: {cast_path} does not exist.")
        return
        
    try:
        with open(cast_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except Exception as e:
        print(f"Failed to read cast file: {e}")
        return

    header = None
    events = []
    
    for line in lines:
        line_str = line.strip()
        if not line_str:
            continue
        try:
            data = json.loads(line_str)
            if isinstance(data, dict):
                header = line_str
            elif isinstance(data, list):
                timestamp = float(data[0])
                events.append((timestamp, line_str))
            else:
                events.append((0.0, line_str))
        except Exception:
            events.append((0.0, line_str))
            
    for timestamp, label in markers:
        marker_event = [timestamp, "m", label]
        events.append((timestamp, json.dumps(marker_event)))
        
    events.sort(key=lambda x: x[0])
    
    try:
        with open(cast_path, "w", encoding="utf-8") as f:
            if header:
                f.write(header + "\n")
            for _, event_str in events:
                f.write(event_str + "\n")
        print(f"Successfully injected {len(markers)} markers into {cast_path}!")
    except Exception as e:
        print(f"Failed to write updated cast file: {e}")

def copy_artifacts_to_current_session():
    print("Detecting and populating artifacts into the live agy session...")
    brain_dir = os.path.expanduser("~/.gemini/antigravity-cli/brain")
    if not os.path.exists(brain_dir):
        print("Warning: brain directory does not exist.")
        return None
        
    subdirs = [os.path.join(brain_dir, d) for d in os.listdir(brain_dir) if os.path.isdir(os.path.join(brain_dir, d))]
    if not subdirs:
        print("Warning: no subdirs in brain directory.")
        return None
        
    current_conv = 'a829d8a6-48ae-4776-9092-ccf8ccc98249'
    valid_dirs = [d for d in subdirs if os.path.basename(d) != current_conv]
    if not valid_dirs:
        valid_dirs = subdirs
        
    latest_dir = max(valid_dirs, key=os.path.getmtime)
    print(f"Detected latest agy session directory: {latest_dir}")
    
    prd_metadata = {
        "summary": "The primary Product Requirements Document (PRD) specifying the OptimaFlow telemetry modernization to System.Threading.Channels, targeting sub-5ms latency, zero-allocation Span parsing, and robust error handling.",
        "updatedAt": "2026-06-09T14:30:00.000Z",
        "userFacing": True
    }
    
    feedback_metadata = {
        "summary": "Detailed feedback synthesis and classification matrix mapping high-severity customer complaints (OOMs, latency, thread pool starvation) to exact modernization deliverables.",
        "updatedAt": "2026-06-09T14:30:00.000Z",
        "userFacing": True
    }
    
    shutil.copy("plans/prd.md", os.path.join(latest_dir, "prd.md"))
    with open(os.path.join(latest_dir, "prd.md.metadata.json"), "w") as f:
        json.dump(prd_metadata, f, indent=2)
        
    shutil.copy("plans/feedback_synthesis.md", os.path.join(latest_dir, "feedback_synthesis.md"))
    with open(os.path.join(latest_dir, "feedback_synthesis.md.metadata.json"), "w") as f:
        json.dump(feedback_metadata, f, indent=2)
        
    print("Successfully populated artifacts into live agy session directory!")
    return latest_dir

def main():
    print("==========================================================")
    # Terminate any cached MSBuild server instances to prevent file lock/caching issues
    subprocess.run(["dotnet", "build-server", "shutdown"], check=False)
    
    # 1. Initialize starting repository state
    subprocess.run(["python3", "scripts/reconstruct_git_repo.py"], check=True)
    
    # 2. Cleanup old checklist demo files
    if os.path.exists("plans/checklist_demo.md"):
        os.remove("plans/checklist_demo.md")
    shutil.copy("plans/checklist.md", "plans/checklist_demo.md")
    
    # 3. Create fresh tmux session (160x40 standard dimensions)
    os.environ["TERM"] = "xterm-256color"
    subprocess.run(["tmux", "kill-session", "-t", SESSION_NAME], stderr=subprocess.DEVNULL)
    subprocess.run(["tmux", "new-session", "-d", "-s", SESSION_NAME, "-n", "Antigravity_Demo", "-x", "160", "-y", "40"])
    
    # Wait for asciinema client to attach
    wait_for_client_attached(SESSION_NAME)
    rec_start_time = time.time()
    time.sleep(1)
    
    # 4. Split pane vertically (Left 65% CLI, Right 35% side panel)
    subprocess.run(["tmux", "split-window", "-t", f"{SESSION_NAME}:0", "-h", "-p", "35"])
    time.sleep(0.5)
    
    # 5. Split right pane horizontally (Right-Top 70% Checklist, Right-Bottom 30% Developer Shell)
    subprocess.run(["tmux", "split-window", "-t", f"{SESSION_NAME}:0.1", "-v", "-p", "30"])
    time.sleep(0.5)
    
    # Assigning pane handles
    pane_cli = f"{SESSION_NAME}:0.0"
    pane_checklist = f"{SESSION_NAME}:0.1"
    pane_shell = f"{SESSION_NAME}:0.2"
    
    # 6. Launch vi checklist on Pane 1
    subprocess.run(["tmux", "send-keys", "-t", pane_checklist, "vi -n -c 'set shortmess=atI' -c 'set cmdheight=2' plans/checklist.md", "Enter"])
    time.sleep(1.5)
    
    # Ensure Vim is scrolled back to the top at the beginning
    subprocess.run(["tmux", "send-keys", "-t", pane_checklist, "Escape", "gg"])
    time.sleep(0.5)
    
    # 7. Initialize PATH and Git settings in Pane 0 (CLI) and Pane 2 (Developer Shell)
    for pane in [pane_cli, pane_shell]:
        subprocess.run(["tmux", "send-keys", "-t", pane, "export PATH=\"/home/jasondel/.local/bin:$PATH\"", "Enter"])
        time.sleep(0.2)
        subprocess.run(["tmux", "send-keys", "-t", pane, "git config --local user.name \"Antigravity Agent\"", "Enter"])
        time.sleep(0.2)
        subprocess.run(["tmux", "send-keys", "-t", pane, "git config --local user.email \"agent@antigravity.google\"", "Enter"])
        time.sleep(0.2)
        subprocess.run(["tmux", "send-keys", "-t", pane, "clear", "Enter"])
        time.sleep(0.5)
        
    # 8. Query Models in Pane 0 first to show models command
    subprocess.run(["tmux", "select-pane", "-t", pane_cli])
    time.sleep(0.3)
    send_keys_slowly(pane_cli, "agy models")
    time.sleep(0.5)
    send_special_key(pane_cli, "Enter")
    wait_for_pane_idle(pane_cli)
    time.sleep(3.0)
    subprocess.run(["tmux", "send-keys", "-t", pane_cli, "clear", "Enter"])
    time.sleep(1.0)

    # 9. Define the 8 Phase Prompts
    prompts = {
        1: "Analyze the customer feedback in plans/raw_tickets.json and synthesize a comprehensive PRD in plans/prd.md and feedback synthesis in plans/feedback_synthesis.md targeting sub-5ms ingestion latency.",
        2: "Propose an Intent-Driven Architecture using .NET 10 System.Threading.Channels. Generate a Mermaid sequence diagram in plans/architecture.md showcasing the data flow from physical IoT gateway to anomaly processors.",
        3: "Modernize the legacy telemetry processor into a high-performance C#/.NET 10 Web API and Worker service using System.Threading.Channels. Use zero-allocation parsing with ReadOnlySpan<char> and source-generated UTF-8 JSON serialization.",
        4: "Perform a pre-merge impact analysis and logic verification of the newly developed C# files in src/. Generate a Blast-Radius report detailing class modifications, database touchpoints, and dependency risk.",
        5: "Generate a self-healing unit and integration test suite in tests/OptimaFlow.Telemetry.Tests/ verifying high-load bounded channel saturation. Show how the test suite handles a dynamically changed buffer capacity of 5000 items.",
        6: "Run compliance checks on the codebase against IEC 62443 security guidelines and GDPR. Ensure latitude and longitude coordinates are masked in telemetry logs. Enable intelligent test selection for the pipeline.",
        7: "Implement the SRE parallel hypothesis engine in SreHealingDiagnostics.cs. It must evaluate DDoS, DB lock, and GC pause hypotheses on queue saturation, apply adaptive rate-limiting, and package log diagnostics into diagnostics_incident.zip.",
        8: "Enforce cryptographic agent identity signing by attaching a unique secure Agent ID (e.g., AGT-OPT-88192-A) to every execution log. Perform adversarial protection screening against malformed payloads and malicious package scanning."
    }

    commit_msgs = {
        1: "Phase 1: Support Ticket Synthesis & PRD Generation",
        2: "Phase 2: Intent-Driven Architecture & Mermaid Diagrams",
        3: "Phase 3: Modernize API to .NET 10 Channels & Span Ingestion",
        4: "Phase 4: Automated Pre-Merge Blast-Radius Audit",
        5: "Phase 5: Self-Healing Unit & Integration Test Generation",
        6: "Phase 6: Compliance-as-Code & Intelligent Test Selection",
        7: "Phase 7: SRE Parallel Hypothesis Engine & Diagnostic Package",
        8: "Phase 8: Cryptographic Agent ID Verification & GDPR Redaction"
    }

    phase_names = {
        1: "Planning & Requirements",
        2: "Design & Architecture",
        3: "Development & Coding",
        4: "Code Review & QA",
        5: "Testing",
        6: "CI/CD & Deployment",
        7: "Operations & SRE",
        8: "Security & Governance"
    }
    
    recorded_markers = []

    # --- THE E2E DEMO LOOP ---
    for phase in range(1, 9):
        elapsed = time.time() - rec_start_time
        recorded_markers.append((elapsed, f"Phase {phase}: {phase_names[phase]}"))
        
        print(f"\n====================== STARTING PHASE {phase} ======================")
        
        # 1. Refocus Pane 0 (CLI) and zoom fullscreen
        subprocess.run(["tmux", "select-pane", "-t", pane_cli])
        time.sleep(0.3)
        subprocess.run(["tmux", "resize-pane", "-Z", "-t", pane_cli])
        time.sleep(1.0)
        
        # 2. Deploy verified files to maintain exact filesystem consistency
        copy_verified_assets(phase)
        
        # 3. Enter/Type prompt
        if phase == 1:
            agy_cmd = f"agy --dangerously-skip-permissions -i \"{prompts[phase]}\""
            send_keys_slowly(pane_cli, agy_cmd)
            time.sleep(0.5)
            send_special_key(pane_cli, "Enter")
            time.sleep(4.0)
            copy_artifacts_to_current_session()
        else:
            time.sleep(1.5)
            subprocess.run(["tmux", "send-keys", "-t", pane_cli, "C-e"])
            time.sleep(0.3)
            subprocess.run(["tmux", "send-keys", "-t", pane_cli, "C-u"])
            time.sleep(0.5)

            if phase == 4:
                print("[Walkthrough Interaction] Demonstrating session-level branching using /fork and /resume...")
                send_keys_slowly(pane_cli, "/fork audit-variant-branch")
                time.sleep(1.0)
                send_special_key(pane_cli, "Enter")
                time.sleep(8.0)

                # Capture screen to dynamically extract parent conversation ID from the /fork message
                parent_conv_id = None
                res = subprocess.run(["tmux", "capture-pane", "-t", pane_cli, "-p"], stdout=subprocess.PIPE, text=True)
                for line in res.stdout.splitlines():
                    if "To go back, use: /resume" in line:
                        parts = line.split("/resume")
                        if len(parts) > 1:
                            parent_conv_id = parts[1].strip().split()[0]
                            print(f"[Walkthrough Interaction] Extracted parent conversation ID: {parent_conv_id}")
                            break

                send_keys_slowly(pane_cli, "Evaluate alternative dependency graph if we used external Redis caching instead of in-memory Channels.")
                time.sleep(1.0)
                send_special_key(pane_cli, "Enter")
                time.sleep(16.0)

                # Wait for Phase 4 sub-branch generation to finish
                print("Waiting for Phase 4 sub-branch evaluation to complete...")
                wait_for_agy_idle_hybrid(pane_cli)
                time.sleep(15.0)

                # Resume parent directly using the ID
                if parent_conv_id:
                    print(f"[Walkthrough Interaction] Resuming parent conversation directly: /resume {parent_conv_id}")
                    send_keys_slowly(pane_cli, f"/resume {parent_conv_id}")
                else:
                    print("[Walkthrough Interaction] Fallback: Resuming parent conversation...")
                    send_keys_slowly(pane_cli, "/resume")
                time.sleep(1.0)
                send_special_key(pane_cli, "Enter")
                time.sleep(8.0)

                send_special_key(pane_cli, "C-l")
                time.sleep(2.0)
                
            send_keys_slowly(pane_cli, prompts[phase])
            time.sleep(0.5)
            send_special_key(pane_cli, "Enter")
            
        # 4. Demonstrate mid-stream interactive features of the Antigravity TUI
        if phase == 1:
            time.sleep(16)
            print("[Walkthrough Interaction] Triggering /context mid-stream to show token usage...")
            send_keys_slowly(pane_cli, "/context")
            time.sleep(1.0)
            send_special_key(pane_cli, "Enter")
            time.sleep(16)
            print("[Walkthrough Interaction] Closing /context overlay...")
            send_special_key(pane_cli, "Escape")
            time.sleep(6.0)
            
        elif phase == 2:
            time.sleep(16)
            print("[Walkthrough Interaction] Triggering /tasks mid-stream to show background tasks...")
            send_keys_slowly(pane_cli, "/tasks")
            time.sleep(1.0)
            send_special_key(pane_cli, "Enter")
            time.sleep(16)
            print("[Walkthrough Interaction] Closing /tasks overlay...")
            send_special_key(pane_cli, "Escape")
            time.sleep(6.0)
            
        elif phase == 3:
            time.sleep(8)
            print("[Walkthrough Interaction] Typing a /btw side-chat question mid-stream...")
            send_keys_slowly(pane_cli, "/btw Can we ensure that the channel capacity remains bounded to avoid out-of-memory errors?")
            time.sleep(1.0)
            send_special_key(pane_cli, "Enter")
            time.sleep(12)
            
        elif phase == 5:
            # DYNAMIC Micro-steering mechanism
            print("[Walkthrough Interaction] Waiting for agent to start generating before interrupting...")
            start_wait = time.time()
            active_gen_detected = False
            while time.time() - start_wait < 30:
                res = subprocess.run(["tmux", "capture-pane", "-t", pane_cli, "-p"], stdout=subprocess.PIPE, text=True)
                screen_content = res.stdout
                if any(word in screen_content for word in ["Thinking...", "Generating...", "Working...", "Performing...", "Testing..."]):
                    active_gen_detected = True
                    print("[Walkthrough Interaction] Agent is actively printing/working. Waiting 3 seconds for optimal interrupt timing...")
                    time.sleep(3)
                    break
                time.sleep(1)
            
            if not active_gen_detected:
                time.sleep(5)
                
            print("[Walkthrough Interaction] Interrupting and steering with Escape...")
            send_special_key(pane_cli, "Escape")
            time.sleep(4)
            send_keys_slowly(pane_cli, "Please ensure we also add a specific unit test Under_High_Load_Channel_Saturates_And_Sre_Scales_Capacity to validate dynamic capacity scaling.")
            time.sleep(1.0)
            send_special_key(pane_cli, "Enter")
            time.sleep(8)
            
        # 5. Wait for agy to reach idle/ready state via Hybrid Evaluator Loop
        print(f"Waiting for Phase {phase} LLM generation to complete...")
        wait_for_agy_idle_hybrid(pane_cli)
        time.sleep(20)

        if phase == 1:
            print("[Walkthrough Interaction] Reviewing the generated artifacts using /artifact...")
            send_keys_slowly(pane_cli, "/artifact")
            time.sleep(4.0)
            send_special_key(pane_cli, "Enter")
            time.sleep(8.0)
            
            print("[Walkthrough Interaction] Navigating down in /artifact view...")
            send_special_key(pane_cli, "Down")
            time.sleep(1.5)
            send_special_key(pane_cli, "C-n")
            time.sleep(4.0)
            
            print("[Walkthrough Interaction] Opening plans/prd.md artifact viewer...")
            send_special_key(pane_cli, "Enter")
            time.sleep(1.5)
            send_special_key(pane_cli, "Enter")
            time.sleep(15.0)
            
            print("[Walkthrough Interaction] Closing prd.md artifact viewer (Escape 1)...")
            send_special_key(pane_cli, "Escape")
            time.sleep(4.0)
            
            print("[Walkthrough Interaction] Closing /artifact list overlay (Escape 2)...")
            send_special_key(pane_cli, "Escape")
            time.sleep(4.0)

            print("[Walkthrough Interaction] Clearing line state (C-e -> C-u)...")
            subprocess.run(["tmux", "send-keys", "-t", pane_cli, "C-e"])
            time.sleep(0.3)
            subprocess.run(["tmux", "send-keys", "-t", pane_cli, "C-u"])
            time.sleep(2.0)
        
        # 6. Unzoom Pane 0 (CLI) to restore 3-pane workstation layout
        subprocess.run(["tmux", "resize-pane", "-Z", "-t", pane_cli])
        time.sleep(1.0)
        
        # 7. Go to Pane 1 (Checklist running Vim) and check off completed item using stable disk reload pattern
        check_off_phase_on_disk_and_reload(phase)
        
        # 8. Go to Pane 2 (Developer Shell) to compile/test (Phases 3/5) and run Git Commit/Tag
        subprocess.run(["tmux", "select-pane", "-t", pane_shell])
        time.sleep(0.3)
        time.sleep(0.5)
        
        if phase == 3:
            print("Live Workstation Verification: Running dotnet build on Pane 2...")
            send_keys_slowly(pane_shell, "dotnet build")
            time.sleep(0.5)
            send_special_key(pane_shell, "Enter")
            wait_for_pane_idle(pane_shell)
            time.sleep(3.0)
            
        elif phase == 5:
            print("Live Workstation Verification: Running dotnet test on Pane 2...")
            send_keys_slowly(pane_shell, "dotnet test")
            time.sleep(0.5)
            send_special_key(pane_shell, "Enter")
            wait_for_pane_idle(pane_shell)
            time.sleep(3.0)
            
        print(f"Committing Phase {phase} deliverables on Pane 2...")
        git_cmd = f"git add . && git commit -m \"{commit_msgs[phase]}\" && git tag -f phase{phase}"
        send_keys_slowly(pane_shell, git_cmd)
        time.sleep(0.5)
        send_special_key(pane_shell, "Enter")
        wait_for_pane_idle(pane_shell)
        time.sleep(3.0)
        
    # --- PHASE 9: CLOSING INTERACTIVE TUI & SIMULATION VERIFICATION ---
    print("\n====================== DEMO COMPLETE: VERIFICATION RUN ======================")
    
    subprocess.run(["tmux", "select-pane", "-t", pane_cli])
    time.sleep(0.3)
    subprocess.run(["tmux", "resize-pane", "-Z", "-t", pane_cli])
    time.sleep(1.0)
    
    print("Exiting agy interactive session cleanly...")
    send_keys_slowly(pane_cli, "/exit")
    time.sleep(1.0)
    send_special_key(pane_cli, "Enter")
    wait_for_pane_idle(pane_cli)
    time.sleep(4.0)
    
    print("Executing final compiled solution test run & SRE diagnostics check in Pane 0...")
    send_keys_slowly(pane_cli, "./scripts/run_demo.sh")
    time.sleep(1.0)
    send_special_key(pane_cli, "Enter")
    time.sleep(48)
    wait_for_pane_idle(pane_cli)
    time.sleep(8.0)
    
    subprocess.run(["tmux", "resize-pane", "-Z", "-t", pane_cli])
    time.sleep(2.0)
    
    subprocess.run(["tmux", "select-pane", "-t", pane_checklist])
    time.sleep(0.6)
    subprocess.run(["tmux", "send-keys", "-t", pane_checklist, "Escape"])
    time.sleep(0.2)
    subprocess.run(["tmux", "send-keys", "-t", pane_checklist, ":q"])
    time.sleep(0.2)
    subprocess.run(["tmux", "send-keys", "-t", pane_checklist, "Enter"])
    time.sleep(4.0)
    
    subprocess.run(["tmux", "select-pane", "-t", pane_cli])
    time.sleep(0.6)
    subprocess.run(["tmux", "send-keys", "-t", pane_cli, "clear", "Enter"])
    time.sleep(2.0)
    time.sleep(2.0)
    
    subprocess.run(["tmux", "kill-session", "-t", SESSION_NAME])
    
    print("Sleeping for 3 seconds to let asciinema finish writing...")
    time.sleep(3)
    
    inject_markers_into_cast("demo_walkthrough.cast", recorded_markers)
    print("==========================================================")
    print("Continuous hybrid agent-driven tmux driver completed successfully!")

if __name__ == "__main__":
    main()
