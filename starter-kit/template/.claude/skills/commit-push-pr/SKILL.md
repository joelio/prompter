---
name: commit-push-pr
description: Commit the current changes, push the branch and open (or update) a pull request. Use when the user says "commit, push, PR" or asks to ship the current work.
disable-model-invocation: true
argument-hint: "[optional notes for the PR]"
allowed-tools: Bash(git branch *) Bash(git status *) Bash(git diff *) Bash(git log *) Bash(git add *) Bash(git commit *) Bash(git switch -c *) Bash(git symbolic-ref *) Bash(gh pr create *) Bash(gh pr view *)
---

<!-- Injected commands run before Claude reads this file. One that fails aborts the whole skill in
     any mode (hence `|| true`), and outside auto mode so does one that isn't pre-approved in
     allowed-tools. Keep them few and safe. -->
## Current state (filled in before you read this)
- Branch: !`git branch --show-current`
- Status: !`git status --short`
- Diff summary: !`git diff HEAD --stat || true`
- Recent commits, to match their style: !`git log --oneline -10 || true`

## Task
1. Find the default branch (`git symbolic-ref --short refs/remotes/origin/HEAD`). If you're on it, create a short, descriptive branch first (`git switch -c`).
2. Stage only the files that belong to this change. Never stage secrets, build output or unrelated edits. If something looks unrelated, ask before including it.
3. Commit with a message that matches the style of the recent commits above.
4. Push with `-u` to set the upstream. The kit's settings ask before `git push`, by design, so an unattended run stops here for approval.
5. Check for an open PR (`gh pr view`). If there is none, create one with `gh pr create`. In the body, say what changed, why, and **how it was verified** (the commands you ran and their results). If a PR already exists, just push and report its URL. In a Claude Code cloud session `gh pr` is blocked, because it uses GitHub's GraphQL API; use the session's built-in GitHub tools or `gh api repos/{owner}/{repo}/pulls` instead.

User notes: $ARGUMENTS
