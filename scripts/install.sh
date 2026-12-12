#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${1:-.}"

mkdir -p "$TARGET/.cursor/rules" "$TARGET/.github" "$TARGET/skills/five-minds"

cp "$REPO_DIR/CLAUDE.md" "$TARGET/CLAUDE.md"
cp "$REPO_DIR/AGENTS.md" "$TARGET/AGENTS.md"
cp "$REPO_DIR/GEMINI.md" "$TARGET/GEMINI.md"
cp "$REPO_DIR/.cursor/rules/five-minds.mdc" "$TARGET/.cursor/rules/five-minds.mdc"
cp "$REPO_DIR/.github/copilot-instructions.md" "$TARGET/.github/copilot-instructions.md"
cp "$REPO_DIR/skills/five-minds/SKILL.md" "$TARGET/skills/five-minds/SKILL.md"

echo "Installed five-minds into: $TARGET"
