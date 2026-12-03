# Claude Code starter kit

A small, opinionated setup you can drop into any project. Everything in it is based on the sources in [`../knowledge.md`](../knowledge.md); tags such as [D1] point to its [source list](../knowledge.md#5-sources). The reasoning behind each piece is in [`../playbook.md`](../playbook.md). `install.sh` needs bash: on Windows, run it in WSL or Git Bash. Start Claude Code at the repo root afterwards, because project settings load from where you start it [D1].

```bash
./install.sh /path/to/project            # copies template/, never overwrites
./install.sh /path/to/project --dry-run  # preview only
```

Using the desktop app, an IDE or Claude Code on the web? The kit works there too, but cloud sessions see only what you commit, and `/commit-push-pr` falls back to `gh api` there. To use `spec` and `kpi-board` in claude.ai chat, run `./package-skills.sh` and upload the ZIPs at Customize > Skills > + > Create skill > Upload a skill. See [`../surfaces.md`](../surfaces.md).

## What gets installed (`template/`)

| File | What it is | Why |
|---|---|---|
| `CLAUDE.md` | A short skeleton: Commands · Verification · Conventions · Gotchas · Decisions | Holds only what Claude can't see in the repo; keep it under 200 lines. The HTML comments in it are guidance that never reaches Claude's context [D1, D2] |
| `.claude/settings.json` | Denies reading or editing `.env`, `.env.local`, `.env.production` (root and nested) and `secrets/**`; asks before `git push`. `.env.example` stays readable | Deny rules hold in every permission mode, including auto [D1]. So do `ask` rules: the `git push` prompt appears even with bypass permissions on. Delete the `ask` entry if you don't want it ([permission modes](https://code.claude.com/docs/en/permission-modes#actions-no-mode-auto-approves)) |
| `.claude/agents/reviewer.md` | A read-only reviewer (`tools: Read, Grep, Glob`) that checks changed files against a spec and skips style. Call it with `@agent-reviewer` and pass the spec and changed files, since it can't run git | An independent reviewer that can't edit, enforced by the harness [D1] |
| `.claude/skills/commit-push-pr/` | `/commit-push-pr`: live git state is filled in before Claude reads it | Boris's most-used command [B1]; dynamic context injection [D4] |
| `.claude/skills/spec/` | `/spec <idea>`: interviews you, writes a testable SPEC.md, then tells you to `/clear` | "Interview me until you could write the spec" [D1] |
| `.claude/skills/lesson/` | `/lesson`: files a correction in the right place (CLAUDE.md, a rule, a skill or a hook) | Turns every mistake into something permanent [B2, B3, D3] |
| `.claude/skills/techdebt/` | `/techdebt`: end-of-session sweep for duplication and leftovers on this branch | From the Claude Code team's tips [B2] |
| `.claude/skills/kpi-board/` | `/kpi-board setup`, then `/kpi-board refresh`: a readiness board with 5–8 KPIs scored 0–100 from evidence, a radar chart, workstreams and a log. Publishes to a claude.ai artifact when you're signed in, otherwise writes `BOARD.md`. Pair it with `/loop 10m /kpi-board refresh` | Progress you can see and check, with every score tied to evidence. `board.py` does the arithmetic so the numbers stay honest |
| `.worktreeinclude` | Copies `.env` and `.env.local` into new worktrees | Worktrees are fresh checkouts, so gitignored files are missing [D1] |
| `.gitignore` additions | `CLAUDE.local.md`, `.claude/settings.local.json` | Keeps personal files out of the repo [D2] |

If the project already has an `AGENTS.md` and no `CLAUDE.md`, the installed `CLAUDE.md` starts with `@AGENTS.md`. Without that line, adding a CLAUDE.md would stop Claude reading AGENTS.md [D2].

## One page for every project (`boards/`)

`boards.py` isn't copied into projects. It runs once per machine and keeps a local status page for all of them without waking Claude, because a timer in a long conversation uses tokens each time [D1]. See [`boards/README.md`](boards/README.md).

## Optional extras (`examples/`): merge by hand

These depend on your stack, so they aren't installed automatically.

| File | Use |
|---|---|
| `settings.hooks.json` | Three hooks to merge into `.claude/settings.json`: Prettier after every edit, the `block-paths.sh` guard, and a **Stop hook** that won't let Claude finish until `tsc` passes. Swap in your own formatter or typecheck commands, and delete what you don't need [D1, D5] |
| `block-paths.sh` | The PreToolUse guard script. Copy it to `.claude/hooks/` and `chmod +x` it. It only covers Claude's file tools, so pair it with deny rules or `/sandbox` [D5] |
| `CLAUDE.example.md` | A finished 9-line CLAUDE.md: the one the eval tested (16 of 16 with it, 0 of 16 without). Use it to see how short a good one is |
| `rule-path-scoped.md` | Template for `.claude/rules/<topic>.md`, which loads only for matching paths [D2] |
| `user-settings.json` | For `~/.claude/settings.json` (personal): a macOS notification when Claude needs you, plus `autoMode.environment` naming your source-control org, which avoids the most common false blocks. `autoMode` is read only from user or managed settings, never project settings; keep `"$defaults"` in the list. `/auto-mode-setup` can draft the entries, and `claude auto-mode config` confirms they loaded ([auto mode config](https://code.claude.com/docs/en/auto-mode-config)) |
| `headless-batch.sh` | A bounded `claude --bare -p` loop over a list (`--max-turns`, `dontAsk`) [D1] |

## Add Anthropic's official plugins too
The kit doesn't copy what Anthropic already maintains. These come from the official marketplace, `claude-plugins-official`, which Claude Code adds on first start ([installing plugins](https://code.claude.com/docs/en/plugins/install)). `--scope project` turns one on for the whole team, and each teammate still installs it once per clone. In a session, the same command is `/plugin install …`; in the desktop app use **+** > **Add plugins**, and in VS Code `/plugins`:

```bash
claude plugin install claude-md-management@claude-plugins-official --scope project  # audit and update CLAUDE.md
claude plugin install hookify@claude-plugins-official --scope project               # make hooks from repeated mistakes
claude plugin install security-guidance@claude-plugins-official --scope project     # security checks on Claude's edits
claude plugin install pr-review-toolkit@claude-plugins-official --scope project     # specialised PR review agents
```

For Claude on GitHub (`@claude` in PRs and issues, or a review on every PR), run `/install-github-app` in Claude Code. It installs the app, adds the secret and writes the workflow using [`anthropics/claude-code-action@v1`](https://github.com/anthropics/claude-code-action) ([GitHub Actions docs](https://code.claude.com/docs/en/github-actions)). How these compare with the kit's own skills is in [`../knowledge.md` §3.10](../knowledge.md#310-use-what-anthropic-already-ships).

## Things the kit leaves to you
- **The real content of CLAUDE.md.** Only you know the gotchas and decisions. Run `/init`, then delete most of what it writes.
- **Run and verify recipes.** Run `/run-skill-generator` once per project: it records how to launch your app as `.claude/skills/run-<name>/`. `/verify` records its own recipe as `.claude/skills/verify/`. With a project skill named `verify` in place, Claude also runs it before each commit [D4]. Commit both.
- **MCP servers.** Add them with `claude mcp add …` and check in `.mcp.json` only for servers the team really uses. Each one costs context on every request [D1].
- **Managed settings** for org-wide guarantees, set by an admin [D1].

## Before you commit it to a team repo
Review `allowed-tools` in the skills. Project skills can pre-approve tools, even in `-p` runs [D4]. The ones here allow only local git commands, `gh pr create/view`, `date -u`, and running `kpi-board`'s own `board.py`.
