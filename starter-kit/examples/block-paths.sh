#!/bin/bash
# PreToolUse hook: block Claude's file-editing tools from touching protected paths.
# Install: copy to .claude/hooks/block-paths.sh, chmod +x, register via settings.hooks.json.
# Exit code 2 blocks the call; stderr is passed back to Claude as the reason.
# Note: this covers Claude's file tools, not shell commands. Pair with permissions.deny or /sandbox.

# Fail closed: without jq, or with input we can't parse, block rather than allow everything.
command -v jq >/dev/null || { echo "Blocked: block-paths.sh needs jq installed" >&2; exit 2; }

INPUT=$(cat)
FILE_PATH=$(jq -r '.tool_input.file_path // .tool_input.notebook_path // empty' <<<"$INPUT" 2>/dev/null) \
  || { echo "Blocked: block-paths.sh couldn't read the tool input" >&2; exit 2; }
FILE_PATH="${FILE_PATH//\\//}"   # normalise Windows separators
# Compare in lower case: macOS and Windows filesystems treat .ENV and .env as the same file.
LOWER=$(printf '%s' "$FILE_PATH" | tr '[:upper:]' '[:lower:]')
BASE="${LOWER##*/}"

# Edit these lists for your project (lower case).
PROTECTED_NAMES=(".env" ".env.local" ".env.production" "package-lock.json" "pnpm-lock.yaml")  # exact filename
PROTECTED_DIRS=("/.git/" "/migrations/" "/src/gen/")                                           # anywhere in path

for name in "${PROTECTED_NAMES[@]}"; do
  if [[ "$BASE" == "$name" ]]; then
    echo "Blocked: $FILE_PATH is a protected file ($name). Ask the user if this edit is really needed." >&2
    exit 2
  fi
done
for dir in "${PROTECTED_DIRS[@]}"; do
  if [[ "/$LOWER" == *"$dir"* ]]; then
    echo "Blocked: $FILE_PATH is under a protected directory ($dir). Ask the user if this edit is really needed." >&2
    exit 2
  fi
done

exit 0
