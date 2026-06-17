# OptimaFlow Telemetry Suite & Antigravity CLI E2E Demo

Welcome to the **OptimaFlow Telemetry Suite**, an end-to-end interactive SDLC demonstration designed to showcase the power and capabilities of the **Antigravity CLI** (`agy`). 

This project simulates a real-world developer workstation, where a developer collaborates interactively with Antigravity inside a `tmux` terminal to modernize, audit, test, and operate a high-performance telemetry ingestion system.

---

## 🚀 Project Overview

The demo walks through a complete software development lifecycle (SDLC) consisting of **8 distinct phases**. Each phase corresponds to a key engineering milestone, starting from raw customer support tickets to modernizing an API using `.NET 10 Channels` and zero-allocation span-based parsing, all the way to SRE incident response and security verification.

An automated terminal simulator (`scripts/tmux_driver.py`) drives a live, interactive `tmux` session, sending real slash commands, typing prompts, interacting with the Antigravity TUI, and recording the entire session using `asciinema`.

---

## 📋 The 8 Phases of the Demo

The repository contains a clean, linear git history with tags representing the state of the workspace at each of the 8 phases:

| Phase | Description | Git Tag | Key Artifacts |
| :--- | :--- | :--- | :--- |
| **Start** | Legacy unmodernized telemetry engine | `start` | `src/LegacyPumpTelemetryProcessor.cs` |
| **Phase 1** | Support Ticket Synthesis & PRD Generation | `phase1` | `plans/feedback_synthesis.md`, `plans/prd.md` |
| **Phase 2** | Intent-Driven Architecture Mapping | `phase2` | `plans/architecture.md` (Mermaid diagrams) |
| **Phase 3** | .NET 10 Ingestion Channel Modernization | `phase3` | `src/OptimaFlow.Telemetry.Api/` |
| **Phase 4** | Automated Pre-Merge Blast-Radius Audit | `phase4` | `plans/audit/blast_radius.md` |
| **Phase 5** | Self-Healing Unit & Integration Tests | `phase5` | `tests/OptimaFlow.Telemetry.Tests/` |
| **Phase 6** | Compliance-as-Code & Test Selection | `phase6` | `plans/audit/compliance_report.md` |
| **Phase 7** | SRE Parallel Hypothesis Engine | `phase7` | `diagnostics_incident.zip` |
| **Phase 8** | Cryptographic Verification & GDPR Redaction | `phase8` | `plans/audit/security_ledger.md`, `demo_walkthrough.cast` |

---

## ⚙️ How the Demo Works

### 1. The Interactive TMUX Driver
Instead of using a static, mock python wrapper, the demo is driven by `scripts/tmux_driver.py` within an isolated `tmux` session. 
- It spawns the **Antigravity CLI** (`agy`) and mimics real developer keystrokes and interactions.
- It leverages a terminal buffer scanner to read the active screen state, intelligently determining when the agent finishes executing in order to proceed with the storyline.
- It displays advanced interactions, including mid-stream "steering", `/tasks`, `/agents`, and contextual file additions (e.g., `@plans/prd.md`).

### 2. Antigravity CLI (`agy`) Features Showcased
The walkthrough is designed to demonstrate that `agy` is far more than a simple terminal chat wrapper; it is an interactive, multi-session agentic terminal environment:
- **Session-Level Branching (`/fork` & `/resume`)** *(Phase 4)*: Clones the active conversation history into a new, independent sandbox session to experiment with alternative designs without losing progress in the primary session.
- **Mid-Stream Interrupt & Steering (`Escape`)** *(Phase 5)*: Demonstrates halting an active agent generation mid-flight to dynamically inject corrective feedback or constraints without restarting the prompt turn.
- **Task & Subagent Orchestration (`/tasks`)** *(Phase 2)*: Opens the interactive Task Manager panel to monitor background execution logs and manage asynchronous subagent operations.
- **Context & Token Auditing (`/context`)** *(Phase 1)*: Opens a real-time visual overlay to inspect files, rules, and token usage currently loaded in the agent's memory.
- **Interactive Artifact Viewer (`/artifacts`)** *(Phase 1)*: Displays a dedicated TUI panel to review and manage plans, PRDs, and code changes generated during the session.

### 3. Agentic AI Orchestration Techniques Showcased
The walkthrough highlights key interaction patterns and methodologies for managing and directing complex AI workflows:
- **Planning-First Grounding (Requirements-before-Code)** *(Phase 1)*: Analyzes raw, unstructured customer support tickets to synthesize a rigorous PRD and alignment report before a single line of code is edited.
- **Architectural Blueprinting (Visual Alignment)** *(Phase 2)*: Outlines the design visually (using Mermaid sequence diagrams) to align the agent's execution model with developer expectations before coding.
- **Contextual Branching & Sandbox Isolation** *(Phase 4)*: Leverages parallel conversation streams to isolate alternative hypotheses, preventing workspace context pollution.
- **Human-in-the-Loop Micro-Steering** *(Phase 5)*: Showcases real-time human-agent pair programming by interrupting and correcting execution paths dynamically.
- **Self-Healing Code Execution** *(Phase 5)*: Directs the agent to author code and tests, execute them, intercept compilation/test output, and recursively fix syntax and logic errors.
- **Automated Critique & Compliance Auditing** *(Phase 6)*: Employs the agent as an independent compliance officer to audit codebase security against strict standards (GDPR, IEC 62443) and automatically remediate vulnerabilities (log masking).
- **Structured Hypothesis Reasoning** *(Phase 7)*: Directs the agent to evaluate multiple operational hypotheses in parallel during saturation, SRE-style, rather than guessing a single root cause.

### 4. Recording the Session
To capture the developer experience exactly as it looks in the terminal, we record the session using `asciinema`.

To record a fresh demo walkthrough:
```bash
./scripts/record_tmux_demo.sh
```
*This script will clear any previous sessions, lock the terminal size to `160 columns x 40 rows` for perfect visibility, spawn the background driver, and attach `asciinema` to record the output.*

---

## 🧹 Restoring & Reconstructing the Pristine Git History

> [!NOTE]  
> Because the interactive `tmux` walkthrough runs live tool calls, builds code, and generates real files in the directory, the workspace files are naturally left in a modified and untracked state once a walkthrough completes.

To clean up the workspace, discard live modifications, and reconstruct a perfect, linear Git history with precise tags corresponding to each phase, run the pristine reconstruction utility:

```bash
python3 scripts/reconstruct_clean_git_history.py
```

### How the Reconstruction Utility Works:
1. **Deliverable Backup**: Copies the final, fully-completed codebase (`src/`, `tests/`), strategic plans (`plans/`), walkthrough recordings (`demo_walkthrough.cast`), and packages to a temporary folder.
2. **Repository Re-initialization**: Invokes `scripts/reconstruct_git_repo.py`, which clears the `.git` database and resets the directory to the pure `start` baseline (with only the legacy processor, `agenda.md`, and starter files).
3. **Commit & Tag Playback**: Iterates through each of the 8 phases chronologically, copying the respective deliverables from the backup folder, checking off the checkpoints in `plans/checklist.md`, staging files, creating a clean commit, and force-tagging the commit with the phase tag (`phase1` to `phase8`).
4. **Final Staging**: Restores scripts, verifies that `git status` is completely clean, and removes the temporary backup folder.

At the end of this process, your workspace will be completely clean and your local history will contain the exact sequence of commits representing the SDLC progression.

---

## 📺 Playing Back the Demo

You have two excellent choices for viewing and engaging with the recorded terminal walkthrough:

### 1. The Hands-On Interactive Simulator (Recommended 🚀)
The demo includes a premium, custom-built Python-driven interactive player that **synchronizes the playback with your live workspace code**.

As the video reaches the completion of each phase, the player **automatically pauses** and checks out the corresponding Git tag (e.g. `phase1` to `phase8`) in the background. Because your editor/IDE automatically detects file modifications on disk, **the code in your editor will instantly morph to match the exact stage of the video!** You can pause, explore, edit, and play-test the live code at that milestone, and when you resume, the simulator will cleanly restore the workspace and keep playing where it left off.

```bash
# Recommended terminal size: 160 columns x 40 rows
./scripts/play_demo.py
```

*   **⏸️ Manual Pause/Resume**: Press `Spacebar` at any millisecond to manually pause the video and check out the nearest Git checkpoint. Press `Spacebar` again to resume.
*   **⏩ Speed Adjustment**: Press `+` or `-` to speed up or slow down the playback dynamically (standard speed is `1.5x`).
*   **⏹️ Clean Exit**: Press `Escape` or `q` to exit. The player will safely restore any previous uncommitted modifications you had before running the demo and return you to your original branch.

### 2. Standard Passive Playback
To view the walkthrough purely as a standard static screencast without local code-synchronization, use the `asciinema` CLI tool:

```bash
# Ensure your terminal window is adequately sized (160x40 recommended)
stty cols 160 rows 40

# Playback the session at 1.5x speed for a smoother presentation
asciinema play -s 1.5 demo_walkthrough.cast
```

If you do not have `asciinema` installed:
```bash
# Ubuntu / Debian
sudo apt-get install asciinema

# macOS
brew install asciinema
```

---

## 🛠️ Requirements & Prerequisites

To execute the demo recorder and reconstruction utilities successfully, ensure you have the following installed on your system:
- **Python 3.8+** (with standard libraries)
- **tmux** (terminal multiplexer)
- **asciinema** (terminal session recorder)
- **Git** (version control system)
- **.NET 10 SDK** (optional, if you wish to run `dotnet test` or execute the telemetry server locally)

---

## 🏛️ System Design and .NET 10 Channels Architecture

The modernized **OptimaFlow Telemetry Suite** achieves ultra-fast, zero-loss, asynchronous ingestion of heavy industrial telemetry through an **Intent-Driven Architecture** powered by **.NET 10 Channels**.

```mermaid
flowchart TD
    Client["Client Gateways"] -- "POST /api/v1/telemetry" --> Controller["TelemetryIngestionController"]
    Controller -- "EnqueueAsync" --> Channel["TelemetryProcessingChannel (Router)"]
    
    subgraph "Bounded Channels (.NET 10)"
        SafetyCh["Safety-Critical Channel<br>Mode: Wait<br>Capacity: 1000"]
        OperationalCh["Operational Channel<br>Mode: DropOldest<br>Capacity: 1000 (Scales to 5000)"]
        DiagnosticCh["Diagnostic Channel<br>Mode: DropWrite<br>Capacity: 1000"]
    end
    
    Channel -- "Classification: Temp >= 100.0 or Press >= 4.0" --> SafetyCh
    Channel -- "Classification: FlowRate == 0.0" --> DiagnosticCh
    Channel -- "Standard Operations" --> OperationalCh
    
    subgraph "Hosted Worker Service"
        Worker["TelemetryProcessorWorker"]
    end
    
    SafetyCh -.->|ReadAllAsync| Worker
    OperationalCh -.->|ReadAllAsync| Worker
    DiagnosticCh -.->|ReadAllAsync| Worker
    
    subgraph "SRE Self-Healing Loop"
        SreService["SreHealingDiagnostics"]
    end
    
    OperationalCh -- "If Queue Depth > 90%" --> SreService
    SreService -- "Evaluate incident parallel tasks" --> SreService
    SreService -- "Scale capacity to 5000" --> OperationalCh
```

### Components Breakdown

1.  **[TelemetryProcessingChannel](file:///home/jasondel/dev/slb-demo/backup_code/src/OptimaFlow.Telemetry.Api/Services/TelemetryProcessingChannel.cs#L15)**: Actively segments incoming telemetry streams based on their immediate operational intent:
    *   **Safety-Critical Queue**: Handled with `BoundedChannelFullMode.Wait`. Ensures we block the producer rather than dropping critical alerts.
    *   **Operational Queue**: Handled with `BoundedChannelFullMode.DropOldest` to prevent memory exhaustion (OOM), while keeping the most recent active telemetry indicators.
    *   **Diagnostic Queue**: Handled with `BoundedChannelFullMode.DropWrite` to shed low-priority diagnostics without degrading core services.
2.  **[TelemetryProcessorWorker](file:///home/jasondel/dev/slb-demo/backup_code/src/OptimaFlow.Telemetry.Worker/Workers/TelemetryProcessorWorker.cs#L1)**: An asynchronous background hosted service consuming from the three readers in parallel via non-blocking, asynchronous read loops (`ReadAllAsync`).
3.  **[TelemetryPayload](file:///home/jasondel/dev/slb-demo/backup_code/src/OptimaFlow.Telemetry.Shared/Models/TelemetryPayload.cs#L6)**: High-performance C# record standardizing parameters. Integrates compilation-validated [TelemetryJsonContext](file:///home/jasondel/dev/slb-demo/backup_code/src/OptimaFlow.Telemetry.Shared/Models/TelemetryPayload.cs#L19) `System.Text.Json` source generation for reflection-free deserialize/serialize tasks.
4.  **[SreHealingDiagnostics](file:///home/jasondel/dev/slb-demo/backup_code/src/OptimaFlow.Telemetry.Worker/Services/SreHealingDiagnostics.cs#L9)**: Evaluates high traffic alarms. Spawns parallel tasks simulating an SRE operator assessing standard avenues (DDoS, lock escalation, GC overhead) and triggers self-healing resolutions (resizing buffer size to 5,000, updating rate-limiting configurations, and bundling operational dumps).

---

## 🔌 Public API Reference

The APIs are designed for extreme concurrency, boasting sub-millisecond route timings during typical loads.

### 🌐 Telemetry Ingestion API

#### 1. Ingest Telemetry Record
*   **Method**: `POST`
*   **Path**: `/api/v1/telemetry`
*   **Description**: Ingests gateway telemetry, performs privacy location scrubbing, and routes to appropriate .NET 10 Channels based on intent classification.
*   **Headers**:
    *   `Content-Type: application/json`
    *   `X-Agent-ID: AGT-OPT-88192-A` (Optional, security traceability identifier)
*   **Body Payload**:
    ```json
    {
      "deviceId": "PUMP_B9",
      "timestamp": "2026-03-29T10:15:30Z",
      "temperature": 98.4,
      "pressure": 3.8,
      "vibration": 0.45,
      "flowRate": 24.5,
      "latitude": 34.0522,
      "longitude": -118.2437
    }
    ```
*   **Response**: `202 Accepted`
    ```json
    {
      "status": "Buffered",
      "queueDepth": 12
    }
    ```

#### 2. Get Telemetry Queue Status
*   **Method**: `GET`
*   **Path**: `/api/v1/telemetry/status`
*   **Description**: Retrieves current internal buffer statistics.
*   **Response**: `200 OK`
    ```json
    {
      "capacity": 1000,
      "pendingItems": 12
    }
    ```

---

## 🧪 Realistic Code Implementation Examples

Below is a complete copy-pasteable example of creating and consuming the lock-free `.NET 10 Channels` pipeline matching the core [TelemetryProcessingChannel](file:///home/jasondel/dev/slb-demo/backup_code/src/OptimaFlow.Telemetry.Api/Services/TelemetryProcessingChannel.cs#L15) design:

### 1. Ingestion Channel Router Definition

```csharp
using System;
using System.Threading.Channels;
using System.Threading.Tasks;

namespace OptimaFlow.Telemetry.Examples
{
    public record TelemetryPayload(string DeviceId, DateTime Timestamp, double Temperature, double Pressure, double FlowRate);

    public class TelemetryProcessingChannel
    {
        private readonly Channel<TelemetryPayload> _safetyChannel;
        private readonly Channel<TelemetryPayload> _operationalChannel;
        private int _operationalCapacity = 1000;

        public TelemetryProcessingChannel()
        {
            // Safety-Critical Stream Channel
            _safetyChannel = Channel.CreateBounded<TelemetryPayload>(new BoundedChannelOptions(1000)
            {
                SingleWriter = false,
                SingleReader = true,
                FullMode = BoundedChannelFullMode.Wait
            });

            // Operational Standard Stream Channel
            _operationalChannel = Channel.CreateBounded<TelemetryPayload>(new BoundedChannelOptions(_operationalCapacity)
            {
                SingleWriter = false,
                SingleReader = true,
                FullMode = BoundedChannelFullMode.DropOldest
            });
        }

        public ChannelReader<TelemetryPayload> SafetyReader => _safetyChannel.Reader;
        public ChannelReader<TelemetryPayload> OperationalReader => _operationalChannel.Reader;

        public async ValueTask EnqueueAsync(TelemetryPayload payload)
        {
            if (payload.Temperature >= 100.0 || payload.Pressure >= 4.0)
            {
                // Safety critical path
                if (!_safetyChannel.Writer.TryWrite(payload))
                {
                    await _safetyChannel.Writer.WriteAsync(payload);
                }
            }
            else
            {
                // Standard operational path
                _operationalChannel.Writer.TryWrite(payload);
            }
        }
    }
}
```
