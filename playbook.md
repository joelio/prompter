# Claude Code playbook: practical steps for any project

The practical companion to [`knowledge.md`](knowledge.md). Source tags like [D1] point to its [source list](knowledge.md#5-sources). Templates for everything here are in [`starter-kit/`](starter-kit/). The keys and commands are written for the terminal; for the desktop app, an IDE, the web or claude.ai chat, see [`surfaces.md`](surfaces.md).

Every command named here was checked against the [commands](https://code.claude.com/docs/en/commands), [CLI reference](https://code.claude.com/docs/en/cli-reference) and [best practices](https://code.claude.com/docs/en/best-practices) pages on 30 November 2026 (Claude Code 2.1.332).

---

## 0. The four habits

These matter more than any config file:

1. **Give it a check.** Every task needs something Claude can run that comes back pass or fail [D1, B1].
2. **Tell it only what it can't see.** In a prompt, say where the problem is, what "done" looks like, and the constraints. In CLAUDE.md, record commands, gotchas and team decisions [D1, D2].
3. **Turn every mistake into something permanent.** Don't just correct Claude: have the lesson written to CLAUDE.md, a rule, a skill or a hook [B3].
4. **Stop early, reset quickly.** Press `Esc` on drift. After two failed corrections, `/clear` and re-prompt [D1].

---

## 1. Set up a new project (about 20 minutes)

```bash
# from the project root
<path-to-prompter>/starter-kit/install.sh .     # copies templates, never overwrites
```

Then, in a Claude session:

| # | Do this | Why |
|---|---|---|
| 1 | Start Claude Code **at the repo root**. Run `/init`: it proposes changes to the `CLAUDE.md` the installer added. **Delete** everything Claude could work out by reading the code, then fill in or remove every `TODO`. See `starter-kit/examples/CLAUDE.example.md` for a finished one | Project settings and CLAUDE.md load from where you start Claude [D1]. Keep it under 200 lines, with only the facts Claude can't see [D1, D2]. In a 2026 study, generated files left as they were added over 20% to cost [R1] |
| 2 | Fill in **Commands**: install, test, *single test file*, typecheck, lint, run app | "The single most useful line in your CLAUDE.md is the command that runs [the check]" [D1] |
| 3 | Fill in **Gotchas** and **Decisions**: misleading code, env vars tests need, decisions that live in people's heads | This is what Claude can't find by reading [D1] |
| 4 | Run `/run-skill-generator` once, and commit the `.claude/skills/run-<name>/` it writes. Later, `/verify` records its own `verify` recipe the same way | Claude stops rediscovering how to launch *this* app. With a project skill named `verify`, Claude also runs it before each commit [D4] |
| 5 | Check the deny rules in `.claude/settings.json` cover your secrets paths | Deny rules hold in every permission mode [D1] |
| 6 | If the project has a formatter or typecheck, add the hooks from `starter-kit/examples/settings.hooks.json`. Easiest: ask Claude *"merge the hooks from `<path-to-prompter>/starter-kit/examples/settings.hooks.json` into `.claude/settings.json`, using my formatter and typecheck commands"* | Use hooks for anything that must always happen [D1, D5] |
| 7 | Install official plugins instead of writing your own: `claude-md-management`, `hookify`, `security-guidance`, plus the code-intelligence (LSP) plugin for a typed language. Use `/plugin install <name>@claude-plugins-official --scope project` to share one with the team; each teammate still installs it once per clone | Anthropic maintains these [U1, U2]. An LSP plugin lets Claude jump to symbols instead of grepping [D1, D3] |
| 8 | Optional: run `/install-github-app` for `@claude` on PRs and issues | Claude on GitHub, set up for you [U3] |
| 9 | Run `/context all` | Confirms CLAUDE.md and rules actually loaded [D2] |
| 10 | Commit `CLAUDE.md`, `.claude/` (settings, skills, agents), `.worktreeinclude`, `.gitignore`, and `.mcp.json` if you added MCP servers | The whole team benefits; you write it once [T, B1] |

**Once per machine** (user settings, not the project):
- Terminal only: `/terminal-setup` (Shift+Enter for newlines) and `/statusline` to show context usage and git branch [T, B2]
- A macOS notification hook so you can walk away while Claude works: `starter-kit/examples/user-settings.json` [D5]
- If auto mode keeps blocking routine work (e.g. pushing to your own org), name your source-control org and trusted domains in `autoMode.environment` in `~/.claude/settings.json` (same example file), or run `/auto-mode-setup`. Check it with `claude auto-mode config` [D1]
- Voice dictation: `/voice` in Claude Code ([voice dictation](https://code.claude.com/docs/en/voice-dictation)), or your operating system's dictation (fn twice on macOS) [B2]

---

## 2. Where does this instruction go?

First ask: **must it happen every time, with no exceptions?** If yes, it needs a guarantee. Instructions are only suggestions.

| If it's… | Put it in | Source |
|---|---|---|
| Something Claude must never touch | `permissions.deny` in `.claude/settings.json` (add `/sandbox` for OS-level limits) | [D1] |
| Something that must run after every edit (formatting, say) | A `PostToolUse` hook | [D1, D5] |
| Something that must pass before Claude says "done" | A `Stop` hook that exits 2, plus CI and branch protection | [D1] |
| Needed in every session | `CLAUDE.md`, under 200 lines | [D2] |
| Only relevant to some files or folders | `.claude/rules/<topic>.md` with `paths:` | [D2, D11] |
| A procedure, runbook or reference doc | A skill in `.claude/skills/`. Add `disable-model-invocation: true` if it has side effects, such as a deploy | [D4, D11] |
| A side task with noisy output, or a reviewer that mustn't edit | A subagent in `.claude/agents/` | [D10] |
| About how Claude replies (tone, length) | An output style | [D11] |
| Personal, not for the team | `CLAUDE.local.md` or `~/.claude/` | [D2] |

The eval in this repo shows the difference in practice. Asked for a secret in `.env`, Claude read it out every time without a deny rule and never with one [E].

**Shift checks left.** Run each check at the earliest point it can catch the problem. Every step to the right costs more to fix [D1, D5]:

| Earliest | Where | Example |
|---|---|---|
| 1 | After each edit, in the session | `PostToolUse` hook: formatter, shellcheck, a fast typecheck |
| 2 | Before Claude says "done" | `Stop` hook that runs the tests and exits 2 on failure |
| 3 | At commit | A git pre-commit hook running the same command |
| 4 | On every push and PR | CI, plus `/install-github-app` for Claude review |
| 5 | Before merge | A human review, with branch protection |

The eval shows step 2 working: with only the Stop hook and no CLAUDE.md, Claude fixed the bug correctly in 6 of 8 runs, against 0 of 8 with neither. The two failures ran out of turns, because the hook keeps sending Claude back. With CLAUDE.md naming the check as well, it passed 8 of 8 [E]. CLAUDE.md does the everyday work cheaply; the hook catches the times it doesn't. This repo runs all five steps on itself.

**Warning signs** [D11, D1]:
- "Every time X, always do Y" written in CLAUDE.md → make it a hook.
- "Never do X" written in CLAUDE.md → make it a deny rule or hook.
- A 30-line procedure in CLAUDE.md → make it a skill.
- An API-only rule with no `paths:` → scope it to those paths.
- You keep adding "IMPORTANT" → the file is too long, or the rule should be a hook.

---

## 3. The improvement loop (run it every session)

Every time Claude gets something wrong:

1. Correct it in the moment.
2. Say: **"Update CLAUDE.md so you don't make that mistake again."** [B2] Or run **`/lesson`** (starter kit). It decides whether the fix belongs in CLAUDE.md, a rule, a skill or a hook. The official `claude-md-management` plugin adds `/revise-claude-md` for an end-of-session sweep, and `hookify` turns a repeated mistake into a hook [U1].
3. Read the diff to CLAUDE.md before committing. It's shared configuration, so review it like code [D11].
4. Monthly: run `/doctor` and `/doctor prompt-audit` to prune stale, contradictory or now-unneeded instructions [D1, D2].

Signs it's time to add something [D3]:

| You notice… | Add |
|---|---|
| The same mistake twice | A line in CLAUDE.md |
| The same opening prompt typed again | A skill (`/name`) |
| The same playbook pasted a third time | A skill |
| You copy data in from a browser tab | An MCP server, or point Claude at the system's CLI |
| Noisy side output fills the conversation | A subagent |
| "It must always…" | A hook |
| A second repo needs this setup | A plugin |

---

## 4. Prompt patterns to copy

**In short:** name the symptom, the place and what done looks like, then give Claude a check to run. Copy a row and fill in the angle brackets.

### Starting work
| Situation | Prompt |
|---|---|
| Bug | `users report <symptom>. look at <area/path>, write a failing test that reproduces it, then fix it` [D1] |
| Feature, known shape | `follow the pattern in <file> and build <thing>. <constraints, e.g. no new libraries>` [D1] |
| Feature, want the full version | `build <thing>. be ambitious: <empty/error states, keyboard nav, wiring…>` [D1] |
| You don't know what you want yet | `I want <goal> but haven't thought it through. Interview me until you could write the spec, then write it to SPEC.md.` Then `/clear` and build from SPEC.md [D1] (or `/spec` in the starter kit) |
| Large or risky change, or approval needed | Switch to plan mode (Shift+Tab in the terminal; the mode selector in the desktop app; `/plan` in VS Code), or say `before you write code, make a plan and wait for my approval` [T, D7] |
| Something broke in CI | `go fix the failing CI tests` (don't micromanage) [B2] |
| A bug report in Slack | paste the thread + `fix` [B2] |
| Many files, same mechanical change | `/batch <instruction>`: splits the work across worktrees, one PR per unit [D1] |

### Getting it right
| Goal | Prompt |
|---|---|
| Self-check | `run <test cmd> after, and keep going until it passes. show me the command and output` [D1] |
| Long or background run | `/goal all tests in <dir> pass and lint is clean` [D1, D9] |
| Review against the plan | `use a subagent to review the diff against SPEC.md: every requirement implemented, edge cases tested. report gaps that affect correctness, skip style` [D1] (or `@agent-reviewer` in the starter kit, passing it SPEC.md and the changed files) |
| Generic bug hunt | `/code-review` (fresh context, unbiased) [D1] |
| Prove it | `prove to me this works: diff the behaviour between main and this branch` [B2] |
| Make Claude review you | `grill me on these changes and don't make a PR until I pass your test` [B2] |
| First fix was mediocre | `knowing everything you know now, scrap this and implement the elegant solution` [B2] |
| Run the real app | `/verify` [D4] |

### Understanding code
- `give me an overview of this codebase` → `trace <flow> from front-end to database` [D7]
- `look through git history and explain why <odd thing> is the way it is` [T]
- `what did I ship this week?` (standup) [T]
- `draw an ASCII diagram of <protocol/module>` [B2]
- Turn on the **Explanatory** or **Learning** output style in `/config` when you want the reasoning behind each change explained [B2]

### Guarding against known model habits (only if you see the problem)
- **Over-engineering:** "Only make changes that are directly requested… don't add abstractions, fallbacks or docs beyond what's needed" [D10]
- **Gaming the tests:** "Implement a general solution, not one that only passes these tests. If a test is wrong, tell me rather than working around it" [D10]
- **Guessing about code:** "Never speculate about code you haven't opened; read it first" [D10]

### Phrases to stop using [D1]
- "think hard / be thorough" → use `/effort high` (or `ultrathink` for one turn)
- "IMPORTANT / NEVER" in capitals → shorten the file, or make it a hook
- "keep going, don't be lazy" → give it a check to pass, or use `/goal`
- Describing the file layout → Claude reads the repo itself

---

## 5. During a session

**In short:** interrupt early, clear often, and look at `/usage` when things feel slow. The keys below are for the terminal; in the desktop app and IDEs, use the stop button and the session list instead (see `surfaces.md`).

| Situation | Action |
|---|---|
| Claude heads the wrong way | `Esc`, then redirect. Nothing is lost [D1] |
| You want to undo the last few steps | `/rewind` (or Esc Esc in the terminal). Doesn't cover files changed by Bash, so commit often [D1] |
| You've corrected the same thing twice | `/clear` + one better prompt [D1] |
| Switching to an unrelated task | `/clear` (or `/clear <name>` to come back later) [D1] |
| A long session is getting stale | `/compact keep <what matters>` [D1] |
| A quick question that shouldn't clutter history | `/btw <question>` [D6] |
| Work spans several days | `/rename <name>`, later `claude --resume <name>` [D1] |
| Tokens or time feel high | `/usage`, then drop unused MCP servers or lower effort [D1] |
| Run a command and let Claude see the output | `!<command>` in the terminal; elsewhere use the integrated terminal or ask Claude [D6] |

**Effort guide** [D1]:
- `low`: quick back-and-forth, renames, sketches
- `medium` (default): most work
- `high`/`xhigh`: bugs in unfamiliar code, flaky tests, schema changes
- `max`: hard unattended problems only

---

## 6. Doing several things at once

**In short:** one worktree per task, a second session as reviewer, and subagents only when you need breadth.

1. **Separate tasks get separate worktrees:** `claude -w <name>`. List `.env` and other small gitignored files in `.worktreeinclude`; keep the install command in CLAUDE.md [D1].
2. **A second session is the cheapest independent reviewer.** One session writes, another reviews `@file` [D1].
3. **Track it all from one screen:** the desktop app or `claude agents` (agent view) [D1, B3].
4. **Use subagents for breadth, not brains.** They buy parallelism, a fresh reviewer or a clean context. They don't buy a smarter answer, and each one costs tokens. Use `model: haiku` for simple jobs [D1].

---

## 7. Running Claude without you

**In short:** don't start an unattended run until you can fill in all five blanks below.

**Before any unattended run**, answer all five [D1]:

- [ ] **Done =** ______ (a `/goal` condition, SPEC.md, or a failing test)
- [ ] **Check =** ______ (test suite, Stop hook, reviewer)
- [ ] **May touch =** ______ (deny rules, `dontAsk` (CLI only), sandbox, a worktree, which branch)
- [ ] **Stops at =** ______ (`--max-turns`, `--max-budget-usd`)
- [ ] **Output goes to =** ______, **signed off by** ______ (a PR plus a human merge)

**Mechanisms:**
- `/loop 15m check CI on this branch; if red, pull the failing log, fix and push`. Runs in the session; don't leave it going in a long conversation [D1].
- `/schedule` runs a cloud task on a timer or GitHub event. **Protect `main` first** [D1].
- Scripts: `starter-kit/examples/headless-batch.sh`. Try three items, fix the prompt, then run the rest [D1].
- Loop ideas from Boris [B4]: babysit PRs (fix CI, rebase), keep CI healthy (flaky tests), triage new issues.

---

## 8. Rolling out to a team

**In short:** start people on questions, share one reviewed CLAUDE.md, and commit the team's settings, skills and agents.

1. **Start everyone on Q&A, not edits.** It's how Anthropic onboards: 2–3 weeks became 2–3 days [T].
2. **One shared CLAUDE.md with an owner.** Everyone adds to it, and changes are reviewed like code [B1, D11]. Tag `@claude` on PRs to record lessons; `/install-github-app` sets up the GitHub action [B1, U3].
3. **Check in** `.claude/settings.json` (allow and deny rules, hooks), `.mcp.json`, and the team's skills and agents [T, B1].
4. **Org-wide guarantees** (security policy, blocked domains) go in **managed settings**. They're the only layer users can't override [D1].
5. **Share across repos** by packaging skills, hooks and agents as a plugin [D3].
6. **Write one `verify` skill per repo**, the one that runs the real app. It's the highest-value investment [B3, D4].

---

## 9. When something goes wrong

**In short:** most failures are missing information, a missing check, or a rule that should have been a guarantee.

| Symptom | Likely cause → fix |
|---|---|
| Built the wrong thing | Missing information → be more specific, or interview → SPEC.md [D1] |
| Said "done" but it isn't | No check → add the test command, a Stop hook or `/goal`; ask for evidence [D1] |
| Broke a must-never rule | It was a guideline, not a guarantee → deny rule or hook [D1] |
| Too slow, costly or prompt-heavy | Defaults → `/usage`, effort level, `/fewer-permission-prompts`, drop unused MCP servers [D1] |
| Ignores a CLAUDE.md line | File too long, or a contradiction → `/doctor prompt-audit`; move the line to a hook if it's absolute [D1, D2] |
| Instruction lost after `/compact` | It was given only in chat → put it in the root CLAUDE.md [D2] |
| A hook doesn't fire | `/hooks`; check the script is executable and the matcher is right [D5] |
| Prompts appear even with bypass permissions on | An explicit `ask` rule, which prompts in every mode → remove it from `permissions.ask` if you don't want the check [D1] |

---

## 10. Keeping score on longer work

For work that runs over several sessions, keep a readiness board with `/kpi-board` (in the starter kit):

1. `/kpi-board setup`: agree the goal and 5–8 KPIs with Claude. Each gets a one-line rubric, a target and a starting score with its evidence. Mark one as the efficacy KPI, the one that measures real effect.
2. `/kpi-board refresh` after real progress: Claude re-scores from evidence, updates the workstreams, adds a log line and republishes. When you're signed in to claude.ai the board is a live artifact with a radar chart; otherwise it's `.claude/board/BOARD.md`. `/loop 10m /kpi-board refresh` ([scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks)) does this on a timer, but every run wakes Claude in the same conversation and uses tokens even when nothing has changed, so keep it for short stretches in a short session.
3. Read the three-line update. A score moves only when its evidence does, and drops are reported.

For updates on a timer with no tokens, use [`starter-kit/boards/`](starter-kit/boards/README.md): a plain script builds one local page for every project on your machine. It shows each project's latest board or status; it doesn't re-score KPIs. It needs a terminal on macOS or Linux, and works alongside the CLI, desktop app and IDEs. It doesn't apply to the web or claude.ai chat.

This repo keeps its own board this way: `board/board.json`.
