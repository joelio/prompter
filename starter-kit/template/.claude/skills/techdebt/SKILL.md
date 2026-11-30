---
name: techdebt
description: End-of-session sweep of this branch's changes for duplicated code, dead code and leftover debris, then fix the safe ones.
disable-model-invocation: true
allowed-tools: Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git merge-base *)
---

## Current state (filled in before you read this)
- Uncommitted: !`git status --short`
- Recent commits: !`git log --oneline -15 || true`

## Task
1. Work out this branch's changes: find the merge-base with the default branch (`git merge-base HEAD origin/HEAD`, or main/master) and diff against it, including uncommitted work.
2. Look only at those changed files and the code they directly touch. Find:
   - **Duplication**: logic that reimplements an existing helper or another part of the change
   - **Leftovers**: debug logging, commented-out code, unused imports or variables, TODOs added in this change
   - **Over-engineering**: abstractions with one caller, options nobody uses, error handling for cases that can't happen
3. List what you find first, most valuable first, with file:line. Then fix the ones that are clearly safe and keep behaviour the same. Run the tests afterwards and show the output.

Don't refactor code this branch didn't touch, and leave anything debatable for me to decide.
