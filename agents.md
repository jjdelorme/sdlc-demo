# Project Context: Antigravity CLI End-to-End SDLC Demo

This project is an interactive, clean, and reproducible end-to-end (e2e) demonstration showcasing the capabilities of the **Antigravity CLI** across the Software Development Life Cycle (SDLC). It tracks the modernization, review, testing, deployment, and operation of the **OptimaFlow Telemetry Suite**—a high-performance industrial IoT telemetry ingestion platform.

## Core Demonstration Objectives
1. **Complete SDLC Walkthrough**: Cover all 8 phases defined in the agenda (`agenda.md`), showcasing specialized agent behaviors (Product Owner, Architect, Engineer, QA, Tester, DevOps/CI-CD, SRE, and SecOps).
2. **Interactive Real-World Feeling**: Prompt-driven, hands-on CLI usage including `@-mentions` for context injection, MCP connections, and advanced skills.
3. **Asciinema Recording with Markers**: Provide an automated, pixel-perfect asciinema screen recording capturing the entire end-to-end interactive demo.
4. **Git Checkpoints (Start & 8 Phase Tags)**: A completely reconciled, clean git history.
   - The initial state (`start` tag) represents the unmodernized "legacy" state with synchronous bottlenecks, raw support tickets, and raw storylines.
   - Each phase culminates in a dedicated git commit and git tag (`phase1` through `phase8`), allowing demonstrators to check out any specific phase live and resume interactively, or let the recording play through.
5. **Interactive UI Check-Off System**: A secondary tmux pane displaying a live checklist, marking off tasks as the demo walks through the phases.

## Agenda & Phase Mapping

| Phase | Agenda Topic | Core CLI Concept Demoed | Target Git Tag |
| :--- | :--- | :--- | :--- |
| **0** | **Start** | Original bottlenecked state (Legacy telemetry parser) | `start` |
| **1** | **Planning & Requirements** | Synthesis of JSON support tickets into an enterprise PRD | `phase1` |
| **2** | **Design & Architecture** | Intent-Driven Architecture (IDA), NL-to-Diagrams via Mermaid | `phase2` |
| **3** | **Development & Coding** | Modernization via lock-free Channels and zero-allocation parsing | `phase3` |
| **4** | **Code Review & QA** | Automated blast-radius reports and structural audit | `phase4` |
| **5** | **Testing** | Self-healing unit/integration tests and browser verification | `phase5` |
| **6** | **CI/CD & Deployment** | Compliance-as-Code pipeline check and test selection | `phase6` |
| **7** | **Operations & SRE** | SRE diagnostics packaging and proactive automated healing | `phase7` |
| **8** | **Security & Governance** | Cryptographic agent identity signing and redacting PII | `phase8` |

## Demonstration Architecture
The demo utilizes:
- **`tmux`**: For splitting the screen into a left pane (interactive CLI walkthrough) and a right pane (live checklist running in vi/vim) to provide visual markers without screen clutter.
- **`asciinema`**: For standard session recordings, outputting a high-fidelity `.cast` file with custom markers aligned with the agenda items.

---

## 📖 AI Agent Guidelines: Markdown and Mermaid Best Practices

To prevent syntax errors and ensure perfect visual rendering across all Markdown engines (such as VS Code extensions, JetBrains, and GitHub), all AI developer agents collaborating on this codebase **must** adhere to these strict visualization standards:

### 1. Always Wrap Labels and Participants in Double Quotes
Wrap all node labels, participant aliases, and transition messages in explicit double quotes if they contain spaces, slashes (`/`), colons (`:`), or parentheses (`()`).
*   **Correct (Sequence):** `actor Dev as "Developer (User)"`
*   **Incorrect (Sequence):** `actor Dev as Developer (User)`
*   **Correct (Flowchart):** `Ch["System.Threading.Channels (Bounded Queue)"]`
*   **Incorrect (Flowchart):** `Ch[System.Threading.Channels (Bounded Queue)]`

### 2. Never Use the Ampersand (`&`) Symbol in Mermaid Diagrams
In Mermaid, `&` is a reserved structural operator used for multi-node linking (e.g., `A & B --> C`). Even inside double quotes, many Markdown-integrated Mermaid compilers will fail to parse it as literal text, throwing compile-time exceptions.
*   **Rule:** Always replace the `&` character with the word `and` inside any Mermaid blocks.
*   **Correct:** `API ->> API: "1. UTF-8 Schema and Rate Limit check"`
*   **Incorrect:** `API ->> API: "1. UTF-8 Schema & Rate Limit check"`

### 3. Handle Flowchart Labels and Comparison Operators Safely
Do not enclose Mermaid flowchart edge labels in double quotes inside `|...|` delimiters (e.g., `-->|"label"|` is invalid and crashes Mermaid parsers with a 'got STR' parse error). 
*   **Rule:** For flowchart link/edge labels, never put double quotes inside `|...|`. 
    - If a label contains spaces, slashes (`/`), colons (`:`), or comparison operators (`<`, `>`), always use the standard, ultra-compatible quoted connector syntax: `A -- "label" --> B`.
    - For multiline flowchart node labels, always use `<br>` tags instead of `\n` to ensure universal compatibility across all Markdown rendering engines.
*   **Correct (Quoted connector syntax):** `API2 -- "TryWrite < 5ms" --> Ch` or `Client -- "POST /api/v1/telemetry" --> Controller`
*   **Correct (Simple unquoted label):** `API2 -->|TryWrite| Ch`
*   **Correct (Multiline node label):** `SafetyCh["Safety-Critical Channel<br>Mode: Wait<br>Capacity: 1000"]`
*   **Incorrect (Quotes inside pipe delimiters):** `API2 -->|"TryWrite < 5ms"| Ch`
*   **Incorrect (Newline in node label):** `SafetyCh["Safety-Critical Channel\nMode: Wait"]`

### 4. Do Not Use Sequence Notes in Flowcharts
Flowcharts (`graph LR` or `graph TD`) do not support sequence diagram note statements like `Note over API1: ...`.
*   **Rule:** In flowcharts, represent annotations using a separate text node linked by a dotted relation (`-.->`).
*   **Correct:**
    ```mermaid
    graph LR
        API1["Web API Controller"] -.-> Note["Blocking 50ms Thread.Sleep"]
    ```
*   **Incorrect:**
    ```mermaid
    graph LR
        API1["Web API Controller"]
        Note over API1: Blocking 50ms Thread.Sleep
    ```


### 5. Git History, Demo Phases, and Workspace Reset/Cleanup Rules

This project uses Git history and sequential tags as an active part of the live demonstration. The automated demo player (`play_demo.py`) and walkthrough drivers checkout specific commits representing development phases on the fly. Therefore, all collaborating agents and developers must adhere to the following rules:

*   **Rule 1: Preserve Git History and Sequential Tags**
    Do not force-push, rebase, or alter existing commit messages and tags (`start`, `phase1` through `phase8`) out-of-order, as the automated interactive presentation relies on their exact names and sequential structure.
*   **Rule 2: Expect Destructive Resets During Reconstruction**
    Be aware that executing git-rebuild scripts—such as `scripts/reconstruct_git_repo.py` or `scripts/reconstruct_clean_git_history.py`—will **completely clear, rebuild, and overwrite** active workspace directories (`src/`, `tests/`, and `plans/`) to align them with pristine checkpoints. Save and back up any ongoing experimental or custom edits before running these scripts.
*   **Rule 3: Ensure `agents.md` is Included in the Initial ('start') Commit**
    The `agents.md` rules and guidelines file **must** exist in the initial baseline state (`start` tag) so that agents checked out at the beginning of the demo are immediately aware of these system rules.
*   **Rule 4: Align Reconstructed Deliverables with the Respective Phases**
    If any phase deliverables or files are modified permanently, you must update the sequential mapping in `scripts/reconstruct_clean_git_history.py` to ensure that when the history is cleanly reconstructed, the modified files are committed and tagged in their proper development phase.


