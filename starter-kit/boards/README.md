# Local boards, no tokens

`boards.py` keeps one status page for every project on your machine. It's plain Python (3.9 or later, nothing to install). It never calls Claude and makes no network requests of its own.

Asking Claude to refresh a dashboard on a timer wakes it each time, even when nothing has changed, and a long conversation makes each wake-up dearer [D1]. Here a script does the routine part, and Claude only logs real events and publishes at milestones.

```bash
boards.py add "My project" ~/src/my-project --status "python3 scripts/status.py"
boards.py log "Release 1.2 shipped"        # run inside the project; Claude, git hooks and scripts can call it
boards.py refresh                          # rebuild ~/.claude/boards/index.html
boards.py schedule                         # macOS: refresh every 30 minutes; --remove to stop
```

- **Status command:** any shell command run in the project folder. JSON becomes tables and anything else is shown as text. Without one, the page shows `.claude/board/board.json` if there is one.
- **Failures:** the page shows the error with the last good result, and one broken project doesn't stop the others. A status command is stopped after 5 minutes, with its child processes (unless one has moved itself to its own session). Make yours exit with an error when it can't get its data: zeros look like a good result.
- **The timer** runs a copy of the script in the boards folder, so changing branch can't alter it. Run `schedule` again after an update. It doesn't run while the Mac is asleep, and the page warns you when it's more than two hours old.
- **Git worktrees:** `log` in a worktree goes to its main checkout's project.
- **Private:** the project list, logs and page live in `~/.claude/boards` (or `$BOARDS_HOME`), readable only by you. Keep them out of any public repo.
- **Trust:** status commands run as you. They come only from your own `projects.json`, never from a project's files, but the script a command names is the project's. Only register projects you trust.
- **Linux:** `boards.py schedule` prints a cron line instead. The timer has only been tried on macOS.

To have Claude log as it works, add this to `~/.claude/CLAUDE.md`, with the real path:

> When something notable happens in a project (a merge, a finished run, a decision), log one line with `python3 /path/to/boards.py log "what happened"`. Don't set up a recurring Claude job to refresh a dashboard.
