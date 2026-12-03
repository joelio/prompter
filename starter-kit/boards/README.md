# Local boards, no tokens

`boards.py` keeps one status page for every project on your machine. It's plain Python (3.9 or later, nothing to install). It never calls Claude and makes no network requests of its own.

Asking Claude to refresh a dashboard on a timer wakes it each time, even when nothing has changed. Here a script does the routine part, and Claude only logs real events and publishes at milestones.

```bash
boards.py add "My project" ~/src/my-project --status "python3 scripts/status.py" --watch 'data/*.jsonl' 'logs/*.jsonl'
boards.py log "Release 1.2 shipped"        # run inside the project; Claude, git hooks and scripts can call it
boards.py refresh                          # rebuild ~/.claude/boards/index.html
boards.py schedule                         # macOS: refresh every 30 minutes; --remove to stop
```

- **Status command:** any shell command run in the project folder. JSON becomes tables and anything else is shown as text. Without one, the page shows `.claude/board/board.json` if there is one.
- **Skipping:** a project whose watched files, log and git HEAD are unchanged isn't re-run, for up to 6 hours.
- **Failures:** the page shows the error and keeps the last good result.
- **Private:** the project list, logs and page live in `~/.claude/boards` (or `$BOARDS_HOME`), readable only by you. Keep them out of any public repo.
- **Trust:** status commands run as you. They come only from your own `projects.json`, never from a project's files, but the script a command names is the project's. Only register projects you trust.
- **Linux:** `boards.py schedule` prints a cron line instead.

To have Claude log as it works, add this to `~/.claude/CLAUDE.md`, with the real path:

> When something notable happens in a project (a merge, a finished run, a decision), log one line with `python3 /path/to/boards.py log "what happened"`. Don't set up a recurring Claude job to refresh a dashboard.
