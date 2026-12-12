#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TARGET="${1:-.}"

mkdir -p "$TARGET/.cursor/rules" "$TARGET/.github" "$TARGET/skills/unslop-mind"

cp "$REPO_DIR/CLAUDE.md" "$TARGET/CLAUDE.md"
cp "$REPO_DIR/AGENTS.md" "$TARGET/AGENTS.md"
cp "$REPO_DIR/GEMINI.md" "$TARGET/GEMINI.md"
cp "$REPO_DIR/.cursor/rules/unslop-mind.mdc" "$TARGET/.cursor/rules/unslop-mind.mdc"
cp "$REPO_DIR/.github/copilot-instructions.md" "$TARGET/.github/copilot-instructions.md"
cp "$REPO_DIR/skills/unslop-mind/SKILL.md" "$TARGET/skills/unslop-mind/SKILL.md"

echo "Installed unslop-mind into: $TARGET"
