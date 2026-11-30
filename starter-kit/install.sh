#!/bin/bash
# Copy the Claude Code starter kit into a project. Never overwrites existing files.
# Usage: install.sh [target-dir] [--dry-run]
set -euo pipefail

KIT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATE="$KIT_DIR/template"
TARGET="."
DRY_RUN=0
for arg in "$@"; do
  case "$arg" in
    --dry-run) DRY_RUN=1 ;;
    -h|--help) sed -n '2,3p' "$0"; exit 0 ;;
    *) TARGET="$arg" ;;
  esac
done

[[ -d "$TARGET" ]] || { echo "error: '$TARGET' is not a directory" >&2; exit 1; }
TARGET="$(cd "$TARGET" && pwd)"
[[ "$TARGET" == "$KIT_DIR" || "$TARGET" == "$KIT_DIR"/* ]] && { echo "error: refusing to install into the kit itself" >&2; exit 1; }

run() { (( DRY_RUN )) || "$@"; }

if (( DRY_RUN )); then echo "Dry run: nothing will be written. Target: $TARGET"; else echo "Installing Claude Code starter kit into: $TARGET"; fi
verb="add   "; (( DRY_RUN )) && verb="would add"
added=0; skipped=0

while IFS= read -r -d '' src; do
  rel="${src#"$TEMPLATE"/}"
  dest="$TARGET/$rel"
  # A project CLAUDE.md can live at ./CLAUDE.md or ./.claude/CLAUDE.md; don't add a second one.
  if [[ "$rel" == "CLAUDE.md" && -e "$TARGET/.claude/CLAUDE.md" ]]; then
    echo "  skip   $rel (.claude/CLAUDE.md exists)"
    skipped=$((skipped + 1))
    continue
  fi
  if [[ -e "$dest" ]]; then
    echo "  skip   $rel (exists)"
    skipped=$((skipped + 1))
    continue
  fi
  run mkdir -p "$(dirname "$dest")"
  if [[ "$rel" == "CLAUDE.md" && -f "$TARGET/AGENTS.md" ]]; then
    # A CLAUDE.md stops Claude reading AGENTS.md on its own, so import it explicitly.
    if (( DRY_RUN )); then
      :
    else
      { printf '@AGENTS.md\n\n'; cat "$src"; } > "$dest"
    fi
    echo "  $verb $rel (imports existing AGENTS.md)"
  else
    run cp "$src" "$dest"
    echo "  $verb $rel"
  fi
  added=$((added + 1))
done < <(find "$TEMPLATE" -type f ! -name '.DS_Store' -print0 | sort -z)

# Keep personal files out of git.
GITIGNORE="$TARGET/.gitignore"
for entry in "CLAUDE.local.md" ".claude/settings.local.json"; do
  if [[ -f "$GITIGNORE" ]] && grep -qxF "$entry" "$GITIGNORE"; then
    continue
  fi
  if (( DRY_RUN )); then
    echo "  would ignore $entry (.gitignore)"
  else
    # Don't glue onto a last line that has no trailing newline.
    if [[ -s "$GITIGNORE" && -n "$(tail -c1 "$GITIGNORE")" ]]; then printf '\n' >> "$GITIGNORE"; fi
    printf '%s\n' "$entry" >> "$GITIGNORE"
    echo "  ignore $entry (.gitignore)"
  fi
done

cat <<EOF

$( (( DRY_RUN )) && echo "Dry run: $added would be added, $skipped skipped." || echo "Done: $added added, $skipped skipped.")

Next, in a Claude Code session in $TARGET:
  1. /init: it proposes changes to CLAUDE.md. Keep only what Claude can't see; fill in or delete every TODO
  2. /run-skill-generator   (records how to launch the app for /run and /verify)
  3. /context all           (confirm CLAUDE.md loaded)
  4. Official plugins: /plugin install claude-md-management@claude-plugins-official --scope project
     (more, and the desktop and VS Code equivalents, in $KIT_DIR/README.md)
  5. Optional hooks: see $KIT_DIR/examples/
  6. Commit CLAUDE.md and .claude/ so the team shares them
EOF
