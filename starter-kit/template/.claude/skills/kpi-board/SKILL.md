---
name: kpi-board
description: "Live readiness board: 5-8 KPIs scored 0-100 from evidence, a radar chart, workstreams and a log. Use for KPI boards, readiness or efficacy scores, or regular progress check-ins."
argument-hint: "[setup | refresh | <what changed>]"
allowed-tools: Bash(python3 ${CLAUDE_SKILL_DIR}/board.py *) Bash(date -u *)
---
Keep one board per project in `.claude/board/board.json`. `board.py`, in this skill's folder (`${CLAUDE_SKILL_DIR}` in Claude Code), checks the file, works out the scores and writes `BOARD.md` next to it. Do the arithmetic with the script, never by hand.

Request: $ARGUMENTS
(If that line still reads as a placeholder, as it does in claude.ai chat, take the request from the user's message.)

## Setup (no board.json yet, or the user says `setup`)
1. Agree the goal in one sentence with the user.
2. Propose 5-8 KPIs. For each, give a name of one or two words, a one-line `rubric` saying what 100 looks like, a `target`, and a starting `score` with a `note` naming the evidence. Mark the KPI that measures real-world effect with `"efficacy": true`. Ask the user to confirm the list before writing it.
3. List the workstreams as `todo`, `doing` or `done`, each with a `progress` percentage and a `next` step.
4. Write `board.json` in the format documented at the top of `board.py`, add a first `log` row, and run `python3 ${CLAUDE_SKILL_DIR}/board.py .claude/board/board.json`.
5. Publish it (see below) and give the user the link.

## Each check-in (`refresh`, or after real progress)
1. Re-score each KPI from evidence you can point to: a command's output, a test result, a file, a measurement. A score changes only when its evidence changes. Update the `note` to name the new evidence.
2. Say when a score goes down, and why. Don't round up.
3. Update the workstreams and add one `log` row saying what changed since the last check-in. Take its time from `date -u +%Y-%m-%dT%H:%M:%SZ`. Never estimate the time.
4. Run `board.py`, then republish.
5. Tell the user in three lines or fewer: readiness now (and the change), the weakest KPI, what you're doing next.

Check in at real milestones, not on a timer: `/loop 10m /kpi-board refresh` works, but each run uses tokens even when nothing has changed. If the machine has a `boards.py` (prompter's `starter-kit/boards`), log each milestone with `boards.py log "what happened"`, and, if `boards.py schedule` has been set up, its timer keeps the local page fresh.

## Publishing
- **As a claude.ai artifact.** This needs the Artifact tool. That means the CLI or the desktop app, signed in to claude.ai on a paid plan, using Anthropic's API, and with the "Data" (dashboard) artifact type available. On Team and Enterprise plans an Owner may need to turn artifacts on. The first time, create the artifact from the Data type. Write `page.html` from this folder as the page, with its `<h1>` set to the project's name. Upload `board.json` as an asset and make it one file dataset with the id `board`. Save the artifact URL in `board.json` as a row `{"kind":"meta","url":...}`. On each refresh, upload the new `board.json` and point the `board` dataset at it. Don't create a second artifact. `page.html` only works inside the Data type; it isn't a standalone page.
- **Without the Artifact tool** (VS Code, another provider, or the Data type missing): `BOARD.md` is the board. Commit it, or show it to the user.
- **In claude.ai chat** (this skill uploaded as a ZIP, with code execution on): there's no repo, so keep `board.json` as a file in the conversation or in the Project's knowledge. Run `board.py` from this skill's folder on that file, and show the `BOARD.md` table. Give the user the updated `board.json` at each check-in so they can keep it.

The upstream `project-artifact` plugin (in `claude-plugins-official`) makes a narrative status page with tabs. Use it when the user wants plans, risks and decisions. Use this skill when they want scored KPIs.
