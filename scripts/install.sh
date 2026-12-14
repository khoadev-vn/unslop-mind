#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"

TARGET="."
FORCE=0
BACKUP=0
AGENT="all"

usage() {
  cat <<'EOF'
Usage: install.sh [TARGET] [--force] [--backup] [--agent <all|claude|cursor|codex|gemini|copilot>]

Options:
  TARGET                 Target repository directory (default: .)
  --force                Overwrite existing rule files
  --backup               Save existing files to <file>.bak (then .bak.1, ...) before overwriting
  --agent <name>         Install only for a specific agent (default: all)
  -h, --help             Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    -h|--help)
      usage
      exit 0
      ;;
    --force)
      FORCE=1
      shift
      ;;
    --backup)
      BACKUP=1
      FORCE=1
      shift
      ;;
    --agent)
      if [[ $# -lt 2 ]]; then
        echo "Error: --agent requires a value." >&2
        exit 2
      fi
      AGENT="$2"
      shift 2
      ;;
    -*)
      echo "Error: unknown option '$1'." >&2
      usage >&2
      exit 2
      ;;
    *)
      TARGET="$1"
      shift
      ;;
  esac
done

mkdir -p -- "$TARGET"
RESOLVED_TARGET="$(cd -- "$TARGET" && pwd)"

if [[ "$RESOLVED_TARGET" == "$REPO_DIR" ]]; then
  echo "Error: target directory '$RESOLVED_TARGET' is the unslop-mind source repository itself." >&2
  exit 1
fi

install_file() {
  local src="$1"
  local rel_dst="$2"
  local dst="$RESOLVED_TARGET/$rel_dst"
  local dst_dir
  dst_dir="$(dirname -- "$dst")"

  mkdir -p -- "$dst_dir"

  if [[ -e "$dst" ]]; then
    if [[ "$BACKUP" -eq 1 ]]; then
      local bak="${dst}.bak" n=1
      while [[ -e "$bak" || -L "$bak" ]]; do
        bak="${dst}.bak.$n"
        n=$((n + 1))
      done
      cp -- "$dst" "$bak"
    elif [[ "$FORCE" -ne 1 ]]; then
      echo "Refusing to overwrite existing '$rel_dst' (use --force or --backup)." >&2
      exit 1
    fi
  fi

  cp -- "$src" "$dst"
}

case "$AGENT" in
  all)
    install_file "$REPO_DIR/CLAUDE.md" "CLAUDE.md"
    install_file "$REPO_DIR/AGENTS.md" "AGENTS.md"
    install_file "$REPO_DIR/GEMINI.md" "GEMINI.md"
    install_file "$REPO_DIR/.cursor/rules/unslop-mind.mdc" ".cursor/rules/unslop-mind.mdc"
    install_file "$REPO_DIR/.github/copilot-instructions.md" ".github/copilot-instructions.md"
    install_file "$REPO_DIR/skills/unslop-mind/SKILL.md" ".claude/skills/unslop-mind/SKILL.md"
    install_file "$REPO_DIR/skills/unslop-mind/SKILL.md" ".agents/skills/unslop-mind/SKILL.md"
    ;;
  claude)
    install_file "$REPO_DIR/CLAUDE.md" "CLAUDE.md"
    install_file "$REPO_DIR/skills/unslop-mind/SKILL.md" ".claude/skills/unslop-mind/SKILL.md"
    ;;
  cursor)
    install_file "$REPO_DIR/.cursor/rules/unslop-mind.mdc" ".cursor/rules/unslop-mind.mdc"
    ;;
  codex)
    install_file "$REPO_DIR/AGENTS.md" "AGENTS.md"
    install_file "$REPO_DIR/skills/unslop-mind/SKILL.md" ".agents/skills/unslop-mind/SKILL.md"
    ;;
  gemini)
    install_file "$REPO_DIR/GEMINI.md" "GEMINI.md"
    install_file "$REPO_DIR/skills/unslop-mind/SKILL.md" ".agents/skills/unslop-mind/SKILL.md"
    ;;
  copilot)
    install_file "$REPO_DIR/.github/copilot-instructions.md" ".github/copilot-instructions.md"
    ;;
  *)
    echo "Error: unsupported --agent '$AGENT' (expected: all, claude, cursor, codex, gemini, copilot)." >&2
    exit 2
    ;;
esac

echo "Installed unslop-mind ($AGENT) into: $RESOLVED_TARGET"
