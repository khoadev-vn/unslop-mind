# Five Minds

> **Five parallel thinking streams distilled from Linus Torvalds, Elon Musk, Charlie Munger, John Carmack, and Richard Feynman — packed into one drop-in file for AI coding agents.**

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](LICENSE)
[![Works With](https://img.shields.io/badge/Agents-Claude%20Code%20%7C%20Cursor%20%7C%20Codex%20%7C%20Gemini%20%7C%20Copilot-blue.svg)](#install)
[![CI](https://img.shields.io/badge/CI-verified-success.svg)](.github/workflows/ci.yml)

Most AI agents only have **one thinking stream**: hear prompt → start typing code.

**Five Minds** gives your coding agent **five parallel thinking streams** before it edits a single line — and forces it to show its thinking in a crisp **5-line Stream Trace**.

[Tiếng Việt (README.vi.md)](README.vi.md) · [Before vs. After Examples](examples/BEFORE_AFTER.md)

---

## The 5 Thinking Streams

```mermaid
flowchart LR
    P["Task / Bug"] --> D["[DATA] Linus Torvalds<br/>Data structures over code"]
    P --> C["[CUT] Elon Musk<br/>First principles & deletion"]
    P --> I["[INVERT] Charlie Munger<br/>Invert & pre-mortem"]
    P --> G["[GROUND] John Carmack<br/>Live context & direct simplicity"]
    P --> F["[PROOF] Richard Feynman<br/>Radical honesty & verification"]
    D --> T["5-Line Stream Trace"]
    C --> T
    I --> T
    G --> T
    F --> T
    T --> O["Surgical, Verified Edit"]
```

| Stream | Thinker | Core Question |
|--------|---------|---------------|
| **`[DATA]`** | **Linus Torvalds** | What data shape or state invariant makes the branches disappear? |
| **`[CUT]`** | **Elon Musk** | What wrapper, flag, layer, or requirement can be deleted before coding? |
| **`[INVERT]`** | **Charlie Munger** | How does this break in real life? Are we fixing the root cause or flattering a bad idea? |
| **`[GROUND]`** | **John Carmack** | What already exists in this repo that we can reuse in one flat, readable function? |
| **`[PROOF]`** | **Richard Feynman** | What is verified vs. guessed? What command proves both happy path and edge case? |

---

## What It Actually Looks Like

Instead of 220 lines of boilerplate classes, your agent thinks in **5 lines** and then ships the clean fix:

```text
[DATA]   OrderStatus = "pending" | "paid" | "failed" | "cancelled" (no boolean soup)
[CUT]    No RetryManagerFactory or strategy hierarchy — one 24-line retryOrder() function
[INVERT] Duplicate webhook or retry after payment? Guard with idempotency key + reject if paid
[GROUND] Reuse existing withTx() helper from src/db/tx.ts and repo's Result error style
[PROOF]  Run unit test: double retry charges once and returns existing paid order
```

See all four real-world scenarios (feature, bug fix, refactor, pushing back on a bad design) in [examples/BEFORE_AFTER.md](examples/BEFORE_AFTER.md).

---

## Install

### One-command copy into any project

**macOS / Linux:**
```bash
./scripts/install.sh /path/to/your-project
```

**Windows (PowerShell):**
```powershell
.\scripts\install.ps1 -Target C:\path\to\your-project
```

### Or grab the single file for your agent

| Agent / Tool | File |
|--------------|------|
| **Claude Code** | `CLAUDE.md` (or `.claude-plugin/plugin.json` / `skills/five-minds/SKILL.md`) |
| **Codex / OpenCode / Aider / Windsurf** | `AGENTS.md` |
| **Gemini CLI / Antigravity** | `GEMINI.md` or `skills/five-minds/SKILL.md` |
| **Cursor** | `.cursor/rules/five-minds.mdc` |
| **GitHub Copilot** | `.github/copilot-instructions.md` |

---

## Why This Feels Different From Long Prompt Lists

- **Not a 500-line essay** — readable by humans and agents in 60 seconds.
- **Not a linear checklist** — five orthogonal perspectives running in parallel catch bugs, bloat, and bad ideas at the same time.
- **Transparent thinking** — the 5-line Stream Trace lets you spot a wrong assumption *before* the agent edits 12 files.
- **Anti-sycophancy built in** — `[INVERT]` explicitly pushes back when a requested design has a structural flaw.

---

## Verify Repository Consistency

```bash
python scripts/verify_repo.py
```

Checks that every agent adapter file exists, is non-empty, and preserves all five streams (`[DATA]`, `[CUT]`, `[INVERT]`, `[GROUND]`, `[PROOF]`).

---

## Repository Layout

```text
five-minds/
├── CLAUDE.md                        # Claude Code rules
├── AGENTS.md                        # Universal agent rules
├── GEMINI.md                        # Gemini CLI / Antigravity rules
├── .cursor/rules/five-minds.mdc     # Cursor rule file
├── .github/copilot-instructions.md  # GitHub Copilot instructions
├── .claude-plugin/plugin.json       # Claude Code plugin metadata
├── skills/five-minds/SKILL.md       # Standard Agent Skill
├── examples/BEFORE_AFTER.md         # 4 real scenarios: Default AI vs. Five Minds
├── scripts/
│   ├── install.sh                   # macOS / Linux installer
│   ├── install.ps1                  # Windows PowerShell installer
│   └── verify_repo.py               # Consistency verifier (0 dependencies)
├── .github/workflows/ci.yml         # Automated consistency check
├── README.md                        # English docs
├── README.vi.md                     # Vietnamese docs
└── LICENSE                          # MIT
```

---

## License

MIT — see [LICENSE](LICENSE). Built by **Astrix**.
