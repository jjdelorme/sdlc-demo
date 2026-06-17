#!/usr/bin/env python3
import sys
import os
import time
import json
import subprocess
import shutil
import select
import tty
import termios

# Config
CAST_FILE = "demo_walkthrough.cast"
DEFAULT_SPEED_MULTIPLIER = 1.5

def log_debug(msg):
    """Writes a debug message with timestamp to debug_player.log."""
    try:
        with open("debug_player.log", "a") as f:
            f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} - {msg}\n")
    except Exception:
        pass


# Milestones/Checkpoints (timestamp_seconds, tag, label)
# Timestamps represent the end of each phase (approximate marker positions)
CHECKPOINTS = [
    (18.5, "phase1", "Phase 1: Support Ticket Synthesis & PRD Generation"),
    (25.2, "phase2", "Phase 2: Intent-Driven Architecture & Mermaid Diagrams"),
    (37.0, "phase3", "Phase 3: Modernize API to .NET 10 Channels"),
    (59.7, "phase4", "Phase 4: Automated Pre-Merge Blast-Radius Audit"),
    (78.4, "phase5", "Phase 5: Self-Healing Unit & QA Integration Tests"),
    (90.4, "phase6", "Phase 6: Compliance-as-Code & Test Selection"),
    (97.3, "phase7", "Phase 7: SRE Parallel Hypothesis Engine"),
]

def run_git(args, capture=False):
    """Safely runs a Git command."""
    try:
        res = subprocess.run(
            ["git"] + args,
            stdout=subprocess.PIPE if capture else subprocess.DEVNULL,
            stderr=subprocess.PIPE if capture else subprocess.DEVNULL,
            text=True,
            check=True
        )
        return res.stdout.strip() if capture else True
    except subprocess.CalledProcessError:
        return "" if capture else False

def get_current_branch():
    """Gets the active branch name or SHA."""
    branch = run_git(["rev-parse", "--abbrev-ref", "HEAD"], capture=True)
    if branch == "HEAD" or not branch:
        # Detached HEAD, return exact SHA
        return run_git(["rev-parse", "HEAD"], capture=True)
    return branch

def print_status_bar(cols, rows, text, bg_code="44"):
    """Draws a beautiful, full-width colored status bar at the bottom line of the terminal."""
    # bg_code: 44 is blue, 42 is green, 41 is red, 45 is magenta
    padded_text = f" {text} "
    padded_text = padded_text.ljust(cols)[:cols]
    
    # \033[s - Save cursor
    # \033[rows;1H - Move cursor to bottom row, column 1
    # \033[1;37;{bg_code}m - Set bold white text, colored background
    # {padded_text} - Draw the status bar
    # \033[m - Reset styling
    # \033[u - Restore cursor
    sys.stdout.write(f"\033[s\033[{rows};1H\033[1;37;{bg_code}m{padded_text}\033[m\033[u")
    sys.stdout.flush()

def clear_status_bar(cols, rows):
    """Clears the status bar at the bottom of the terminal."""
    # Clear the entire bottom line
    sys.stdout.write(f"\033[s\033[{rows};1H\033[K\033[u")
def clear_status_bar(cols, rows):
    """Clears the status bar at the bottom of the terminal."""
    # Clear the entire bottom line
    sys.stdout.write(f"\033[s\033[{rows};1H\033[K\033[u")
    sys.stdout.flush()

def read_key(timeout=0.0):
    """Reads a single key or escape sequence from stdin non-blockingly."""
    try:
        if select.select([sys.stdin], [], [], timeout) == ([sys.stdin], [], []):
            char = sys.stdin.read(1)
            if char == "\x1b":
                # Check for escape sequence
                if select.select([sys.stdin], [], [], 0.05) == ([sys.stdin], [], []):
                    next_char = sys.stdin.read(1)
                    if next_char == "[":
                        if select.select([sys.stdin], [], [], 0.05) == ([sys.stdin], [], []):
                            seq_char = sys.stdin.read(1)
                            if seq_char == "C":
                                return "key_right"
                            elif seq_char == "D":
                                return "key_left"
                            elif seq_char == "A":
                                return "key_up"
                            elif seq_char == "B":
                                return "key_down"
                return "key_esc"
            return char
    except Exception:
        pass
    return None

def main():
    if not os.path.exists(CAST_FILE):
        print(f"Error: Asciicast walkthrough file '{CAST_FILE}' not found.")
        print("Please run this command from the root of the workspace directory.")
        sys.exit(1)

    # 1. Verify terminal geometry
    cols, rows = shutil.get_terminal_size()
    if cols < 160 or rows < 40:
        print("\n\033[1;33m⚠️  WARNING: Terminal size is currently smaller than the recommended 160x40.\033[m")
        print(f"   Current size: {cols} columns x {rows} rows.")
        print("   For the best visual fidelity and to prevent panel wrapping, please resize your window.")
        input("\nPress ENTER to proceed anyway, or Ctrl+C to cancel and resize...")

    # 2. Get and preserve current workspace Git state
    starting_branch = get_current_branch()
    print(f"\n🚀 Launching OptimaFlow Interactive Walkthrough...")
    print(f"👉 Current branch/HEAD: \033[1;36m{starting_branch}\033[m")
    print("🧹 Stashing any active modifications to ensure clean execution...")
    
    # We will checkout the starting state
    has_changes = run_git(["status", "--porcelain"], capture=True) != ""
    if has_changes:
        run_git(["stash", "save", "Agy Walkthrough Autostash"])
        print("💡 Active changes have been stashed. They will be restored when you exit the player.")

    print("Checking out baseline 'start' tag...")
    run_git(["checkout", "start"])

    # Read cast file events
    try:
        with open(CAST_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()
    except Exception as e:
        print(f"Error reading cast file: {e}")
        sys.exit(1)

    if not lines:
        print("Error: Empty cast file.")
        sys.exit(1)

    try:
        header = json.loads(lines[0].strip())
    except Exception as e:
        print(f"Error parsing cast file header: {e}")
        sys.exit(1)

    events = []
    for line in lines[1:]:
        line_str = line.strip()
        if not line_str:
            continue
        try:
            event = json.loads(line_str)
            if isinstance(event, list) and len(event) >= 3 and event[1] == "o":
                events.append(event)
        except Exception:
            pass

    print(f"Loaded {len(events)} playback frames. Starting interactive console session...")
    
    total_duration = events[-1][0] if events else 0.0
    CHAPTER_TIMES = [0.0] + [cp[0] for cp in CHECKPOINTS] + [total_duration]

    def get_next_chapter_time(t):
        for ct in CHAPTER_TIMES:
            if ct > t + 0.5:
                return ct
        return CHAPTER_TIMES[-1]

    def get_prev_chapter_time(t):
        for ct in reversed(CHAPTER_TIMES):
            if ct < t - 0.5:
                return ct
        return CHAPTER_TIMES[0]

    time.sleep(1.5)

    # Put terminal stdin in raw mode for non-blocking single character reading
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    
    speed_factor = DEFAULT_SPEED_MULTIPLIER
    paused = False
    current_checkpoint_idx = 0
    current_tag = "start"

    # Save screen cursor and state, clear screen
    sys.stdout.write("\033[H\033[2J")
    sys.stdout.flush()

    try:
        tty.setraw(fd)
        
        # Flush any startup terminal query responses
        time.sleep(0.05)
        try:
            termios.tcflush(fd, termios.TCIFLUSH)
        except Exception:
            pass
        
        prev_time = 0.0
        start_time = time.time()
        accum_elapsed = 0.0

        idx = 0
        while idx < len(events):
            cols, rows = shutil.get_terminal_size()
            event = events[idx]
            timestamp, _, data = event

            # Calculate delay
            dt = timestamp - prev_time
            if dt < 0:
                dt = 0.0

            # Dynamic loop for sleep to support manual real-time pause/resume and key checks
            sleep_needed = dt / speed_factor
            sleep_start = time.time()
            while (time.time() - sleep_start) < sleep_needed:
                # Check for keyboard inputs non-blockingly
                if select.select([sys.stdin], [], [], 0.01) == ([sys.stdin], [], []):
                    char = sys.stdin.read(1)
                    
                    if char == " ":  # Spacebar = Manual Pause
                        paused = True
                        print_status_bar(cols, rows, f"⏸️  [MANUALLY PAUSED] Workspace checked out to '{current_tag}'. Press SPACE to resume, 'q' to quit...", "45")
                        
                        # Checkout the current active tag so the user can interact
                        run_git(["checkout", current_tag])
                        
                        # Loop until spacebar is pressed again to resume
                        while paused:
                            if select.select([sys.stdin], [], [], 0.1) == ([sys.stdin], [], []):
                                r_char = sys.stdin.read(1)
                                if r_char == " ":
                                    paused = False
                                    clear_status_bar(cols, rows)
                                    # Reset changes to prevent conflicts on next checkouts
                                    run_git(["reset", "--hard"])
                                    run_git(["clean", "-fd"])
                                elif r_char in ["q", "\x03"]:  # 'q' or ESC = Exit
                                    raise KeyboardInterrupt()
                    
                    elif char == "+":  # Speed up
                        speed_factor = min(10.0, speed_factor + 0.25)
                    elif char == "-":  # Slow down
                        speed_factor = max(0.25, speed_factor - 0.25)
                    elif char in ["q", "\x03"]:  # 'q' or Ctrl+C = Exit
                        raise KeyboardInterrupt()

                # Print live interactive speed overlay on the bottom right (non-obtrusive)
                speed_text = f"Speed: {speed_factor:.2f}x [+/- to adjust, Space to pause]"
                sys.stdout.write(f"\033[s\033[{rows};{cols - len(speed_text) - 2}H\033[1;30;47m {speed_text} \033[m\033[u")
                sys.stdout.flush()
                
                time.sleep(0.005)

            # Write raw terminal characters
            sys.stdout.write(data)
            sys.stdout.flush()
            prev_time = timestamp

            # Check if we have crossed a logical milestone checkpoint
            if current_checkpoint_idx < len(CHECKPOINTS):
                cp_time, tag, label = CHECKPOINTS[current_checkpoint_idx]
                if timestamp >= cp_time:
                    current_tag = tag
                    current_checkpoint_idx += 1
                    
                    # Milestone Paused Block
                    print_status_bar(cols, rows, f"🏁 [CHECKPOINT] {label} completed! Checked out code to '{tag}'. Press ENTER to proceed...", "44")
                    
                    # Update local workspace files for human exploration
                    run_git(["checkout", tag])
                    
                    # Block until ENTER or Space is pressed to resume
                    waiting = True
                    while waiting:
                        if select.select([sys.stdin], [], [], 0.1) == ([sys.stdin], [], []):
                            r_char = sys.stdin.read(1)
                            if r_char in ["\r", "\n", " "]:
                                waiting = False
                                clear_status_bar(cols, rows)
                                # Clean up any interactive sandbox edits the user made before resuming the show
                                run_git(["reset", "--hard"])
                                run_git(["clean", "-fd"])
                            elif r_char in ["q", "\x1b"]:
                                raise KeyboardInterrupt()

            idx += 1

        # End of video reached
        cols, rows = shutil.get_terminal_size()
        run_git(["checkout", "phase8"])
        print_status_bar(cols, rows, "🏁 Walkthrough complete! Checked out code to 'phase8'. Press ENTER to close and restore workspace...", "42")
        waiting = True
        while waiting:
            if select.select([sys.stdin], [], [], 0.1) == ([sys.stdin], [], []):
                r_char = sys.stdin.read(1)
                if r_char in ["\r", "\n", " "]:
                    waiting = False

    except KeyboardInterrupt:
        pass
    finally:
        # Restore terminal settings
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        
        # Restore original Git branch
        print("\n\n🧹 Restoring workspace Git state...")
        run_git(["reset", "--hard"])
        run_git(["clean", "-fd"])
        run_git(["checkout", starting_branch])
        
        # Restore stash if applicable
        if has_changes:
            run_git(["stash", "pop"])
            print("💡 Restored your original local modifications from stash!")

        print("\033[1;32m✅ Interactive session closed cleanly. Welcome back!\033[m\n")

if __name__ == "__main__":
    main()
