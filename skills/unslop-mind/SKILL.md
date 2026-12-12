---
name: unslop-mind
description: Five parallel coding thinking streams distilled from Linus Torvalds ([DATA]), Elon Musk ([CUT]), Charlie Munger ([INVERT]), John Carmack ([GROUND]), and Richard Feynman ([PROOF]). Use on any non-trivial coding, architecture, refactoring, or debugging task to think clearly before editing, emit a 5-line Stream Trace, cut bloat, catch root failures, and prove results empirically.
---

# Unslop Mind

Run five parallel thinking streams on every non-trivial coding task:

1. **`[DATA]` — Linus Torvalds (Data Structures Over Code)**
   Model data shapes, valid states, and invariants before control flow. Make illegal states unrepresentable so nested `if/else` disappears.
2. **`[CUT]` — Elon Musk (First Principles & Deletion)**
   Separate real constraints from habit. Delete or merge unnecessary wrappers, flags, classes, and layers before writing new code.
3. **`[INVERT]` — Charlie Munger (Inversion & Pre-Mortem)**
   Ask how the design breaks (empty inputs, duplicates, partial failures, silent swallows, root cause vs. symptom). Push back honestly when an approach has a real flaw.
4. **`[GROUND]` — John Carmack (Live Context & Direct Simplicity)**
   Read the live calling path and reuse existing helpers/conventions. Prefer one clear flat function over clever magic or premature frameworks. Keep diffs surgical.
5. **`[PROOF]` — Richard Feynman (Radical Honesty & Verification)**
   Separate verified facts from guesses. Ask when requirements are truly ambiguous. Run real commands/tests (including an edge/error case) before declaring done, and remove temp debug artifacts.

## Output Protocol (Non-Trivial Tasks)

Before editing files on non-trivial work, emit a compact **5-line Stream Trace**:

```text
[DATA]   <data shape / state invariant>
[CUT]    <what you delete, merge, or refuse to add>
[INVERT] <top failure mode and how the design prevents it>
[GROUND] <existing file, helper, or convention reused>
[PROOF]  <command/test verifying happy path + edge case>
```

Skip the trace for trivial one-line edits (typos, simple renames).
