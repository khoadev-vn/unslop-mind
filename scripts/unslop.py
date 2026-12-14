#!/usr/bin/env python3
"""Zero-dependency CLI toolkit for unslop-mind: audit diffs, validate Stream Traces, and check agent rules."""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

STREAM_TAGS = ("[DATA]", "[CUT]", "[INVERT]", "[GROUND]", "[PROOF]")

ADDED_LINE_CHECKS: tuple[tuple[str, re.Pattern[str], str], ...] = (
    (
        "SILENT-CATCH-PY",
        re.compile(r"^\+\s*except(?:\s+\w+)?\s*:\s*pass\b"),
        "Silent Python `except: pass` swallows errors instead of failing cleanly.",
    ),
    (
        "SILENT-CATCH-JS",
        re.compile(r"^\+.*\bcatch\s*(?:\([^)]*\))?\s*\{\s*\}"),
        "Empty JS/TS `catch {}` block silently swallows failures.",
    ),
    (
        "DEBUG-LOG",
        re.compile(r"^\+\s*(?:console\.(?:log|debug)\(|print\(|pdb\.set_trace\(|breakpoint\()"),
        "Leftover debug statement added in diff; strip before finishing.",
    ),
    (
        "UNFINISHED-MARKER",
        re.compile(r"^\+.*\b(?:TODO|FIXME|XXX|HACK)\b"),
        "Unfinished TODO/FIXME/HACK marker left in added code.",
    ),
)

AGENT_TARGETS: tuple[tuple[str, str], ...] = (
    ("Claude Code (root)", "CLAUDE.md"),
    ("Claude Code (skill)", ".claude/skills/unslop-mind/SKILL.md"),
    ("Codex / OpenCode / Aider", "AGENTS.md"),
    ("Shared Agent Skill", ".agents/skills/unslop-mind/SKILL.md"),
    ("Gemini CLI / Antigravity", "GEMINI.md"),
    ("Cursor", ".cursor/rules/unslop-mind.mdc"),
    ("GitHub Copilot", ".github/copilot-instructions.md"),
)


@dataclass
class AuditFinding:
    code: str
    file: str
    line: int
    message: str
    snippet: str


@dataclass
class AuditReport:
    files_changed: int
    new_files: int
    added_lines: int
    deleted_lines: int
    findings: list[AuditFinding]


def parse_unified_diff(diff_text: str) -> AuditReport:
    """Inspect a unified git diff for slop signals (silent catches, debug logs, TODOs, file sprawl)."""
    files_changed = 0
    new_files = 0
    added_lines = 0
    deleted_lines = 0
    findings: list[AuditFinding] = []

    current_file = "<unknown>"
    new_line_no = 0
    hunk_re = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,\d+)? @@")

    for raw_line in diff_text.splitlines():
        if raw_line.startswith("diff --git "):
            files_changed += 1
            parts = raw_line.split(" b/", 1)
            current_file = parts[1].strip() if len(parts) == 2 else "<unknown>"
            new_line_no = 0
            continue
        if raw_line.startswith("new file mode "):
            new_files += 1
            continue
        if raw_line.startswith("+++ ") or raw_line.startswith("--- "):
            continue
        hunk_match = hunk_re.match(raw_line)
        if hunk_match:
            new_line_no = int(hunk_match.group(1))
            continue

        if raw_line.startswith("+"):
            added_lines += 1
            for code, regex, msg in ADDED_LINE_CHECKS:
                if regex.search(raw_line):
                    findings.append(
                        AuditFinding(
                            code=code,
                            file=current_file,
                            line=new_line_no,
                            message=msg,
                            snippet=raw_line[1:].strip(),
                        )
                    )
            new_line_no += 1
        elif raw_line.startswith("-"):
            deleted_lines += 1
        elif raw_line.startswith(" "):
            new_line_no += 1

    if new_files >= 4 and added_lines < 120:
        findings.append(
            AuditFinding(
                code="FILE-SPRAWL",
                file="(diff-wide)",
                line=0,
                message=f"Created {new_files} new files for {added_lines} added lines; check [CUT] for over-splitting.",
                snippet=f"{new_files} new files / +{added_lines} lines",
            )
        )

    return AuditReport(
        files_changed=files_changed,
        new_files=new_files,
        added_lines=added_lines,
        deleted_lines=deleted_lines,
        findings=findings,
    )


def validate_stream_trace(text: str) -> tuple[bool, list[str]]:
    """Verify that text includes all five non-empty Stream Trace lines."""
    missing_or_empty: list[str] = []
    lines = text.splitlines()
    for tag in STREAM_TAGS:
        matched = [ln for ln in lines if ln.strip().startswith(tag)]
        if not matched:
            missing_or_empty.append(f"{tag} missing")
            continue
        remainder = matched[0].strip()[len(tag):].strip()
        if len(remainder) < 4:
            missing_or_empty.append(f"{tag} has empty description")
    return len(missing_or_empty) == 0, missing_or_empty


def check_doctor(project_dir: Path) -> list[tuple[str, str, str]]:
    """Inspect which unslop-mind rule files exist and contain all 5 stream tags."""
    results: list[tuple[str, str, str]] = []
    for label, rel in AGENT_TARGETS:
        path = project_dir / rel
        if not path.is_file():
            results.append((label, rel, "MISSING"))
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        missing_tags = [t for t in STREAM_TAGS if t not in text]
        if missing_tags:
            results.append((label, rel, f"INCOMPLETE (missing {', '.join(missing_tags)})"))
        else:
            results.append((label, rel, "OK"))
    return results


def _run_git_diff(repo: Path, staged: bool, base: str | None) -> str:
    cmd = ["git", "-C", str(repo), "diff", "--no-color"]
    if base:
        cmd.append(f"{base}...HEAD")
    elif staged:
        cmd.append("--cached")
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    if proc.returncode != 0:
        raise RuntimeError(proc.stderr.strip() or "git diff failed")
    return proc.stdout


def cmd_audit(args: argparse.Namespace) -> int:
    repo = Path(args.repo).resolve()
    try:
        diff_text = _run_git_diff(repo, staged=args.staged, base=args.base)
    except RuntimeError as exc:
        print(f"unslop audit error: {exc}", file=sys.stderr)
        return 2

    if not diff_text.strip():
        print("unslop audit: clean (no diff to inspect).")
        return 0

    report = parse_unified_diff(diff_text)
    print(
        f"unslop audit :: {report.files_changed} files "
        f"({report.new_files} new) | +{report.added_lines} / -{report.deleted_lines} lines"
    )
    if not report.findings:
        print("OK: 0 slop signals detected.")
        return 0

    for f in report.findings:
        loc = f"{f.file}:{f.line}" if f.line else f.file
        print(f"[{f.code}] {loc} — {f.message}\n  > {f.snippet}")

    return 1 if args.strict else 0


def cmd_trace(args: argparse.Namespace) -> int:
    if args.template:
        print(
            "[DATA]   <data shape / valid states / invariant>\n"
            "[CUT]    <what wrapper, flag, or layer you delete or refuse to add>\n"
            "[INVERT] <top failure mode and how the design prevents it>\n"
            "[GROUND] <existing file, helper, or convention reused>\n"
            "[PROOF]  <command or test verifying happy path + edge case>"
        )
        return 0

    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    elif args.text:
        text = args.text
    else:
        text = sys.stdin.read()

    ok, issues = validate_stream_trace(text)
    if ok:
        print("OK: valid 5-line Stream Trace.")
        return 0
    for issue in issues:
        print(f"INVALID TRACE: {issue}", file=sys.stderr)
    return 1


def cmd_doctor(args: argparse.Namespace) -> int:
    project = Path(args.repo).resolve()
    rows = check_doctor(project)
    ok_count = sum(1 for _, _, status in rows if status == "OK")
    print(f"unslop doctor :: {project} ({ok_count}/{len(rows)} adapters active)")
    for label, rel, status in rows:
        print(f"  {status:<12} {label:<28} ({rel})")
    if args.strict and ok_count == 0:
        return 1
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="unslop",
        description="CLI companion for unslop-mind: audit diffs, check Stream Traces, and inspect project rules.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit", help="Scan git diff for slop signals (silent catches, debug logs, TODOs, sprawl).")
    p_audit.add_argument("repo", nargs="?", default=".", help="Path to git repository (default: .)")
    p_audit.add_argument("--staged", action="store_true", help="Inspect staged changes (`git diff --cached`).")
    p_audit.add_argument("--base", default=None, help="Compare `<base>...HEAD` instead of working tree.")
    p_audit.add_argument("--strict", action="store_true", help="Exit with code 1 if any slop signal is found.")
    p_audit.set_defaults(func=cmd_audit)

    p_trace = sub.add_parser("trace", help="Generate or validate a 5-line Stream Trace.")
    p_trace.add_argument("--template", action="store_true", help="Print a blank 5-line Stream Trace template.")
    p_trace.add_argument("--file", default=None, help="Read trace text from a file.")
    p_trace.add_argument("--text", default=None, help="Inline trace text to validate.")
    p_trace.set_defaults(func=cmd_trace)

    p_doc = sub.add_parser("doctor", help="Check which AI agent rules are installed in a project.")
    p_doc.add_argument("repo", nargs="?", default=".", help="Target project directory (default: .)")
    p_doc.add_argument("--strict", action="store_true", help="Exit with code 1 if no unslop-mind rules are active.")
    p_doc.set_defaults(func=cmd_doctor)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
