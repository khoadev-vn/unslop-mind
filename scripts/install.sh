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

SOURCES=()
DESTS=()

install_file() {
  SOURCES+=("$1")
  DESTS+=("$2")
}

# Refuse anything that would make a copy fail halfway or land somewhere else.
check_destination() {
  local rel_dst="$1"
  local path="$RESOLVED_TARGET"
  local parts i
  IFS=/ read -r -a parts <<< "$rel_dst"

  for i in "${!parts[@]}"; do
    path="$path/${parts[$i]}"
    if [[ -L "$path" ]]; then
      echo "Refusing to write through the link '$path' (it could change files elsewhere)." >&2
      exit 1
    fi
    if [[ $i -lt $((${#parts[@]} - 1)) && -e "$path" && ! -d "$path" ]]; then
      echo "Refusing to install: '$path' is a file, but a folder is needed there." >&2
      exit 1
    fi
  done

  if [[ -d "$path" ]]; then
    echo "Refusing to install: '$path' is a folder, but a file is needed there." >&2
    exit 1
  fi
  if [[ -e "$path" && "$FORCE" -ne 1 ]]; then
    echo "Refusing to overwrite existing '$rel_dst' (use --force or --backup)." >&2
    exit 1
  fi
}

copy_file() {
  local src="$1"
  local dst="$RESOLVED_TARGET/$2"

  mkdir -p -- "$(dirname -- "$dst")"

  if [[ "$BACKUP" -eq 1 && -e "$dst" ]]; then
    local bak="${dst}.bak" n=1
    while [[ -e "$bak" || -L "$bak" ]]; do
      bak="${dst}.bak.$n"
      n=$((n + 1))
    done
    cp -- "$dst" "$bak"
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

for rel_dst in "${DESTS[@]}"; do
  check_destination "$rel_dst"
done
for i in "${!DESTS[@]}"; do
  copy_file "${SOURCES[$i]}" "${DESTS[$i]}"
done

echo "Installed unslop-mind ($AGENT) into: $RESOLVED_TARGET"
