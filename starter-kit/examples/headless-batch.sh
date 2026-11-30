#!/bin/bash
# Run one bounded, non-interactive Claude task per line of a list file.
# Usage: headless-batch.sh files.txt "Migrate {} to the new logger API and commit."
# Try it on 3 items first, fix the prompt, then run the rest.
# Pattern from code.claude.com/docs/en/best-practices ("Run Claude from a script").
#
# --bare skips your CLAUDE.md, hooks, skills, plugins and MCP servers, but still applies the
# permission rules in your settings files, so deny rules hold. It needs ANTHROPIC_API_KEY
# (or an apiKeyHelper). Drop --bare if the run needs project hooks or CLAUDE.md.
#
# Each line of the list goes into a prompt that may edit files and commit without asking.
# Use a list you trust, and run it in a worktree or a branch you can throw away.
set -euo pipefail

usage="usage: $0 <list-file> <prompt containing {} as the item placeholder>"
list="${1:?$usage}"
template="${2:?$usage}"

while IFS= read -r item || [[ -n "$item" ]]; do
  [[ -z "$item" || "$item" == \#* ]] && continue
  prompt="${template//\{\}/$item} Reply OK or FAIL on the last line."
  echo "== $item"
  # </dev/null: claude -p reads stdin, which would otherwise swallow the rest of the list.
  claude --bare -p "$prompt" \
    --allowedTools "Read,Edit,Bash(git add *),Bash(git commit *)" \
    --permission-mode dontAsk \
    --max-turns 20 </dev/null \
    | tail -1 || echo "FAIL (exited non-zero, possibly the turn limit)"
done < "$list"
