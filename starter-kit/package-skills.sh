#!/bin/bash
# Zip the starter kit's skills for claude.ai (Customize > Skills > + > Create skill > Upload a skill).
# Each ZIP has the skill folder at its root, as claude.ai expects.
# Usage: package-skills.sh [out-dir=dist/skills] [skill ...]   (default: the skills that work in chat)
set -euo pipefail

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$KIT_DIR/template/.claude/skills"
case "${1:-}" in -h|--help) sed -n '2,4p' "$0"; exit 0 ;; esac
OUT="${1:-$KIT_DIR/../dist/skills}"
shift || true
# spec and kpi-board work in claude.ai chat. The rest need a repo and git, so they stay Claude Code only.
SKILLS=("$@"); [[ ${#SKILLS[@]} -gt 0 ]] || SKILLS=(spec kpi-board)

command -v zip >/dev/null || { echo "error: zip is not installed" >&2; exit 1; }
mkdir -p "$OUT"
OUT="$(cd "$OUT" && pwd)"
for s in "${SKILLS[@]}"; do
  [[ -f "$SRC/$s/SKILL.md" ]] || { echo "error: no skill named '$s'" >&2; exit 1; }
  rm -f "$OUT/$s.zip"
  stage="$(mktemp -d)"; cp -R "$SRC/$s" "$stage/"
  # claude.ai rejects frontmatter keys outside the Agent Skills spec, so drop Claude Code-only ones
  # (argument-hint, disable-model-invocation, ...). See code.claude.com/docs/en/skills.
  python3 - "$stage/$s/SKILL.md" <<'PY'
import re, sys
p = sys.argv[1]
head, body = open(p).read().split("---", 2)[1:]
keep = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
lines, skipping = [], False
for line in head.strip("\n").splitlines():
    key = re.match(r"([A-Za-z0-9_-]+):", line)
    if key:
        skipping = key.group(1) not in keep
    if not skipping:
        lines.append(line)
open(p, "w").write("---\n" + "\n".join(lines) + "\n---" + body)
PY
  (cd "$stage" && zip -qr "$OUT/$s.zip" "$s" -x '*.DS_Store' '*__pycache__*')
  rm -rf "$stage"
  echo "  wrote $OUT/$s.zip"
done
echo "Upload each ZIP at claude.ai: Customize > Skills > + > Create skill > Upload a skill. Code execution must be on."
