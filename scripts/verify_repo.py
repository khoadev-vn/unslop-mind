#!/usr/bin/env python3
"""Zero-dependency consistency checker for the unslop-mind rule pack."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

REQUIRED_FILES = (
    ".gitattributes",
    "CLAUDE.md",
    "AGENTS.md",
    "GEMINI.md",
    ".cursor/rules/unslop-mind.mdc",
    ".github/copilot-instructions.md",
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    "skills/unslop-mind/SKILL.md",
    "examples/BEFORE_AFTER.md",
    "scripts/install.sh",
    "scripts/install.ps1",
    "scripts/unslop.py",
    "hooks/pre-commit",
    "hooks/claude-settings.example.json",
    "pyproject.toml",
    "README.md",
    "README.vi.md",
    "LICENSE",
)

STREAM_FILES = (
    "CLAUDE.md",
    "AGENTS.md",
    "GEMINI.md",
    ".cursor/rules/unslop-mind.mdc",
    ".github/copilot-instructions.md",
    "skills/unslop-mind/SKILL.md",
    "README.md",
    "README.vi.md",
)

EXECUTABLE_SCRIPTS = (
    "scripts/install.sh",
    "scripts/verify_repo.py",
    "scripts/unslop.py",
    "hooks/pre-commit",
)

STREAM_TAGS = ("[DATA]", "[CUT]", "[INVERT]", "[GROUND]", "[PROOF]")


def verify(repo_root: Path) -> list[str]:
    errors: list[str] = []

    for rel in REQUIRED_FILES:
        path = repo_root / rel
        if not path.is_file():
            errors.append(f"MISSING: {rel}")
        elif path.stat().st_size == 0:
            errors.append(f"EMPTY: {rel}")

    for rel in STREAM_FILES:
        path = repo_root / rel
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8")
        for tag in STREAM_TAGS:
            if tag not in text:
                errors.append(f"MISSING TAG {tag} in {rel}")

    for rel in EXECUTABLE_SCRIPTS:
        path = repo_root / rel
        if path.is_file():
            raw = path.read_bytes()
            if b"\r\n" in raw:
                errors.append(f"CRLF LINE ENDINGS in {rel} (expected LF)")

    if (repo_root / ".git").exists():
        for rel in EXECUTABLE_SCRIPTS:
            proc = subprocess.run(
                ["git", "-C", str(repo_root), "ls-files", "--stage", "--", rel],
                capture_output=True,
                text=True,
                check=False,
            )
            line = proc.stdout.strip()
            if line and not line.startswith("100755 "):
                errors.append(f"MISSING +x BIT (expected 100755) on {rel}: {line}")

    plugin_path = repo_root / ".claude-plugin" / "plugin.json"
    if plugin_path.is_file():
        try:
            meta = json.loads(plugin_path.read_text(encoding="utf-8"))
            for key in ("name", "version", "description", "skills"):
                if key not in meta:
                    errors.append(f"plugin.json missing key: {key}")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in plugin.json: {exc}")

    marketplace_path = repo_root / ".claude-plugin" / "marketplace.json"
    if marketplace_path.is_file():
        try:
            mp = json.loads(marketplace_path.read_text(encoding="utf-8"))
            for key in ("name", "owner", "plugins"):
                if key not in mp:
                    errors.append(f"marketplace.json missing key: {key}")
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in marketplace.json: {exc}")

    return errors


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    errors = verify(repo_root)
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1
    print(f"OK: {len(REQUIRED_FILES)} files verified and all 5 stream tags present across {len(STREAM_FILES)} adapters.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
