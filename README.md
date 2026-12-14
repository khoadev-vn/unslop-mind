<p align="center">
  <img src="assets/logo.png" width="96" height="96" alt="unslop-mind logo" />
</p>

# Unslop Mind

> **One drop-in file that replaces single-stream AI guessing with five parallel thinking streams — distilled from Linus Torvalds, Elon Musk, Charlie Munger, John Carmack, and Richard Feynman.**

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](LICENSE)
[![Agents](https://img.shields.io/badge/Works%20with-Claude%20Code%20%7C%20Cursor%20%7C%20Codex%20%7C%20Gemini%20%7C%20Copilot-blue.svg)](#installation)
[![CI](https://github.com/khoadev-vn/unslop-mind/actions/workflows/ci.yml/badge.svg)](https://github.com/khoadev-vn/unslop-mind/actions/workflows/ci.yml)

[English](README.md) · [Tiếng Việt](README.vi.md) · [Before vs. After Examples](examples/BEFORE_AFTER.md)

---

## The Problem

Most AI coding agents only have **one thinking stream**: hear prompt → start typing code.

That single stream creates the same predictable failure modes in every codebase:

- **Wrong data shape** → five layers of nested `if/else` and boolean flags that allow impossible states.
- **Compulsive addition** → new factories, wrappers, and helper files when one 20-line function works.
- **Blind optimism & sycophancy** → flattering flawed designs and patching crash symptoms instead of root causes.
- **No grounding** → inventing duplicate helpers without reading how the repo actually works.
- **Confident guessing** → claiming *"done, should work"* without running a real command or edge case.

---

## The Unslop Mind

Instead of a slow essay or a linear checklist, **Unslop Mind** runs five orthogonal thinking streams in parallel before editing code:

```mermaid
flowchart LR
    P["Task / Bug"] --> D["[DATA] Linus Torvalds<br/>Data structures over code"]
    P --> C["[CUT] Elon Musk<br/>First principles & deletion"]
    P --> I["[INVERT] Charlie Munger<br/>Invert & pre-mortem"]
    P --> G["[GROUND] John Carmack<br/>Live context & simplicity"]
    P --> F["[PROOF] Richard Feynman<br/>Radical honesty & verification"]
    D --> T["5-Line Stream Trace"]
    C --> T
    I --> T
    G --> T
    F --> T
    T --> O["Minimal, Verified Edit"]
```

| Stream | Thinker | Principle | What It Forces the Agent to Ask |
|--------|---------|-----------|---------------------------------|
| **`[DATA]`** | **Linus Torvalds** | *Data structures over code* | What data shape or state invariant makes illegal states impossible and removes branches? |
| **`[CUT]`** | **Elon Musk** | *First principles & deletion* | What wrapper, flag, layer, or requirement can be deleted or merged before writing code? |
| **`[INVERT]`** | **Charlie Munger** | *Invert, always invert* | How does this break first? Are we fixing the root cause or flattering a flawed design? |
| **`[GROUND]`** | **John Carmack** | *Live context & direct simplicity* | What already exists in this repo that fits in one clear, flat function? |
| **`[PROOF]`** | **Richard Feynman** | *Do not fool yourself* | What is verified vs. guessed? Which real command proves both happy path and edge case? |

---

## The 5-Line Stream Trace

Before any non-trivial edit, the agent surfaces its thinking in **exactly 5 lines**:

```text
[DATA]   OrderStatus = "pending" | "paid" | "failed" | "cancelled" (no boolean soup)
[CUT]    No RetryManagerFactory or strategy hierarchy — one 24-line retryOrder() function
[INVERT] Duplicate webhook or retry after payment? Guard with idempotency key + reject if paid
[GROUND] Reuse existing withTx() helper from src/db/tx.ts and repo's Result error style
[PROOF]  Run unit test: double retry charges once and returns existing paid order
```

You can read the agent's entire plan in **5 seconds** and stop a wrong assumption *before* it edits ten files.

See 4 full scenarios (feature, bug fix, refactor, pushing back on a bad design) in [examples/BEFORE_AFTER.md](examples/BEFORE_AFTER.md).

---

## Installation

### Option A — Claude Code Plugin (global)
```text
/plugin marketplace add khoadev-vn/unslop-mind
/plugin install unslop-mind@unslop-mind
```

### Option B — Drop into a single project
Copy the file for your agent directly into your repo:

| Agent / Tool | Target path in your project |
|--------------|-----------------------------|
| **Claude Code** | `CLAUDE.md` (and/or `.claude/skills/unslop-mind/SKILL.md`) |
| **Codex / OpenCode / Aider / Windsurf** | `AGENTS.md` (and/or `.agents/skills/unslop-mind/SKILL.md`) |
| **Gemini CLI / Antigravity** | `GEMINI.md` (and/or `.agents/skills/unslop-mind/SKILL.md`) |
| **Cursor** | `.cursor/rules/unslop-mind.mdc` |
| **GitHub Copilot** | `.github/copilot-instructions.md` |

### Option C — One-command installer (safe by default)

Refuses to overwrite existing rule files unless `--force` or `--backup` is passed, and supports installing for a single agent with `--agent`:

**macOS / Linux:**
```bash
./scripts/install.sh /path/to/your-project
./scripts/install.sh /path/to/your-project --backup --agent claude
```

**Windows (PowerShell):**
```powershell
.\scripts\install.ps1 -Target C:\path\to\your-project
.\scripts\install.ps1 -Target C:\path\to\your-project -Backup -Agent claude
```

---

## How to Know It's Working

You will notice the behavioral shift on the first non-trivial prompt:

- **Shorter, flatter diffs** — fewer brand-new files, wrappers, and speculative helpers.
- **Explicit data modeling first** — cleaner state enums/unions instead of tangled boolean flags.
- **Honest pushback** — the agent flags structural flaws before implementing a bad idea.
- **Smaller blast radius** — edits touch only what the task requires and reuse repo helpers.
- **Real verification output** — no more *"done, should work"* without an executed command or test.

---

## When to Skip the Trace

For trivial one-line edits (typos, formatting, simple renames), Unslop Mind explicitly skips the 5-line trace and executes directly — no ceremony when it isn't needed.

---

## Built-in CLI & Guardrail Hooks (`unslop`)

Beyond prompt rules, `unslop-mind` includes a zero-dependency Python CLI (`scripts/unslop.py`) and optional Git / Claude Code hooks:

```bash
# 1. Audit your staged or working diff for AI slop (silent catches, debug logs, TODOs, file sprawl)
python scripts/unslop.py audit --staged --strict

# 2. Check which AI agent rules are active in any project
python scripts/unslop.py doctor /path/to/your-project

# 3. Print a Stream Trace template or validate a PR/commit trace
python scripts/unslop.py trace --template
```

Optional enforcement:
- **Git pre-commit hook:** copy `hooks/pre-commit` to `.git/hooks/pre-commit` (`chmod +x`).
- **Claude Code Stop hook:** see `hooks/claude-settings.example.json` to run `unslop audit` automatically when Claude finishes a task.

---

## Verify Repository Consistency

```bash
python scripts/verify_repo.py
```

Checks that every adapter file exists, is non-empty, contains valid plugin/marketplace JSON, and preserves all five stream tags (`[DATA]`, `[CUT]`, `[INVERT]`, `[GROUND]`, `[PROOF]`).

---

## Structure

```text
unslop-mind/
├── CLAUDE.md                        # Claude Code project rules
├── AGENTS.md                        # Codex / universal agent rules
├── GEMINI.md                        # Gemini CLI / Antigravity rules
├── .cursor/rules/unslop-mind.mdc     # Cursor rule
├── .github/copilot-instructions.md  # GitHub Copilot instructions
├── .claude-plugin/
│   ├── plugin.json                  # Claude Code plugin metadata
│   └── marketplace.json             # Claude Code marketplace manifest
├── skills/unslop-mind/SKILL.md       # Portable Agent Skill
├── examples/BEFORE_AFTER.md         # 4 scenarios: Default AI vs. Unslop Mind
├── scripts/
│   ├── install.sh                   # macOS / Linux installer
│   ├── install.ps1                  # Windows PowerShell installer
│   └── verify_repo.py               # Zero-dependency consistency checker
├── .github/workflows/ci.yml         # Automated CI check
├── README.md                        # English README
├── README.vi.md                     # Vietnamese README
└── LICENSE                          # MIT
```

---

## Acknowledgments

- Thanks to [@DongDuong2001](https://github.com/DongDuong2001) for reporting and detailing the `v1.0.0` installer and `SKILL.md` path issues in [#1](https://github.com/khoadev-vn/unslop-mind/issues/1).

---

## License

MIT — see [LICENSE](LICENSE). Built by **Nguyen Vo Anh Khoa**.
