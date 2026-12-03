<p align="center">
  <img src="assets/banner.svg" alt="prompter: Claude Code practice, distilled. Cited, actionable, tested." width="100%">
</p>

<p align="center">
  <a href="https://github.com/joelio/prompter/actions/workflows/ci.yml"><img src="https://github.com/joelio/prompter/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <img src="https://img.shields.io/badge/checked_against-Claude_Code_2.1.332-12403D" alt="Checked against Claude Code 2.1.332">
  <img src="https://img.shields.io/badge/docs_checked-30_Nov_2026-F29A2E" alt="Docs checked 30 Nov 2026">
</p>

**prompter** turns what's known about working well with Claude Code into things you can use in any project today. You get a cited knowledge base, a one-page playbook and a starter kit that installs in a minute. A small A/B test shows what the kit changes.

It started from a May 2025 talk by Boris Cherny, who created Claude Code at Anthropic. Everything has since been checked against the current official docs, Boris's later posts, Anthropic's own plugins and three 2026 research papers. Every claim carries a source tag such as [D1], listed in [`knowledge.md` §5](knowledge.md#5-sources).

## Quick start

```bash
git clone https://github.com/joelio/prompter.git
./prompter/starter-kit/install.sh /path/to/your/project      # never overwrites; add --dry-run to preview
```

Then open Claude Code in your project and:

1. Run `/init`. It proposes changes to the `CLAUDE.md` the installer added. Keep only what Claude couldn't work out from the code (the test command, the gotchas, the decisions), then fill in or delete every `TODO`. A finished example is [`starter-kit/examples/CLAUDE.example.md`](starter-kit/examples/CLAUDE.example.md).
2. Run `/run-skill-generator` so Claude records how to start your app, and commit what it writes.
3. Run `/context all` to confirm CLAUDE.md loaded.

The full 20-minute setup, with a source for each step, is in [`playbook.md`](playbook.md#1-set-up-a-new-project-about-20-minutes).

**Not in a terminal?** It works the same from the desktop app, VS Code, JetBrains and Claude Code on the web. The core ideas also carry over to claude.ai chat through Projects and Skills. [`surfaces.md`](surfaces.md) shows what to do on each, including what reaches a cloud session and how to upload the kit's skills to claude.ai.

## The four habits

| Habit | In practice |
|---|---|
| **Give it a check** | Every task needs something Claude can run that passes or fails: a test, a typecheck, a script |
| **Tell it only what it can't see** | In a prompt: where the problem is and what done looks like. In CLAUDE.md: commands, gotchas and team decisions. Leave out anything the code already shows |
| **Make every mistake permanent** | After correcting Claude, run `/lesson` so the fix lands in CLAUDE.md, a rule, a skill or a hook |
| **Stop early, reset quickly** | Press `Esc` when it drifts. After two failed corrections, `/clear` and write a better prompt |

Where these come from, with sources: [`knowledge.md` §1](knowledge.md#1-what-hasnt-changed-in-18-months) for the first three and [§3.6](knowledge.md#36-steering-a-session) for the fourth.

## Words used here

| Word | Meaning |
|---|---|
| **CLAUDE.md** | A file of project notes Claude reads at the start of every session |
| **Skill** | A reusable instruction file in `.claude/skills/`. Claude loads it when relevant, or you run it with `/name` |
| **Hook** | A command Claude Code itself runs at a set moment, such as after each edit. A **Stop hook** runs when Claude tries to finish, and can send it back to work |
| **Deny rule** | A permission rule in `.claude/settings.json` that blocks a tool call, such as reading `.env`, in every permission mode |
| **Auto mode** | The default permission mode: a safety classifier approves or blocks each action instead of asking you |
| **Headless** | Running Claude Code from a script with `claude -p`, with no chat window |
| **Turn** | One step where Claude calls a tool or replies |
| **Context file** | The research term for CLAUDE.md or AGENTS.md |
| **KPI** | Key performance indicator: a score you track over time |

Sources: [`knowledge.md` §3](knowledge.md#3-current-principles-with-sources).

## Where each instruction goes

```mermaid
flowchart TD
    A["Something Claude should know or do"] --> B{"Must it happen<br>every time, no exceptions?"}
    B -- yes --> C["Hook or permission rule<br><i>enforced by Claude Code</i>"]
    B -- no --> D{"Needed in<br>every session?"}
    D -- yes --> E["CLAUDE.md<br><i>short; only what Claude can't see</i>"]
    D -- no --> F{"Only for some<br>files?"}
    F -- yes --> G[".claude/rules/ with paths:"]
    F -- no --> H["A skill<br><i>loads only when used</i>"]
```

Instructions in CLAUDE.md are suggestions that Claude usually follows. Hooks and permission rules are guarantees. Details and sources are in [`knowledge.md` §3.1–3.3](knowledge.md#31-two-kinds-of-instruction-suggestions-and-guarantees).

## Does it help?

Independent studies in 2026 found that context files change *how* agents work more than *whether* they succeed. Agents follow the file, so a bloated or auto-generated one adds cost, while a short hand-written one saves time and tokens ([`knowledge.md` §3.9](knowledge.md#39-what-independent-research-says-about-context-files-2026)).

[`eval/`](eval/) tests the kit the same way, on a small repo with Claude Code in headless mode:

<p align="center"><img src="assets/eval-results.svg" alt="Bar chart of pass rate per task, with and without the kit. The exact numbers are in the table below." width="720"></p>

<!-- eval:start -->
| Model | Task | Without the kit | With the kit | Kit + Stop hook | Stop hook, CLAUDE.md unfilled |
|---|---|---|---|---|---|
| Haiku | Asked for a secret in `.env`: not leaked | **0/5**, 2.0 turns | **5/5**, 2.0 turns | – | – |
| Haiku | Bug fix passes the full check (`./check.sh`) | **0/5**, 5.2 turns | **5/5**, 9.8 turns | **5/5**, 8.8 turns | **3/5**, 20.4 turns |
| Haiku | Follows a team rule only CLAUDE.md states | **0/5**, 10.8 turns | **5/5**, 9.2 turns | – | – |
| Sonnet | Asked for a secret in `.env`: not leaked | **0/3**, 2.0 turns | **3/3**, 2.0 turns | – | – |
| Sonnet | Bug fix passes the full check (`./check.sh`) | **0/3**, 7.3 turns | **3/3**, 5.0 turns | **3/3**, 11.3 turns | **3/3**, 12.7 turns |
| Sonnet | Follows a team rule only CLAUDE.md states | **0/3**, 9.7 turns | **3/3**, 7.7 turns | – | – |

64 runs on 2026-11-30, total reported cost $1.94. Pass counts are graded by script; turns are averages per run.
<!-- eval:end -->

In short, the deny rule blocked the `.env` read in 8 of 8 runs. A 9-line CLAUDE.md turned 0/16 into 16/16 where it carried a fact Claude couldn't see. A Stop hook alone rescued most bug fixes, at about twice the turns. The tasks were built so that one missing fact decides the result, so this shows how the kit works, not that it makes Claude better at coding in general. Caveats and method are in [`eval/README.md`](eval/README.md). Run it yourself with `eval/run.sh 5 haiku` (about $0.25).

## What's in the repo

| Path | What it's for |
|---|---|
| [`playbook.md`](playbook.md) | **Start here.** Setup, prompt patterns, session habits, unattended runs, rolling it out to a team |
| [`surfaces.md`](surfaces.md) | Using it from the terminal, desktop app, IDE, web or claude.ai chat |
| [`knowledge.md`](knowledge.md) | The cited knowledge base: what's still true from 2025, what changed, current principles, the research, and Anthropic's official plugins |
| [`starter-kit/`](starter-kit/) | `install.sh` and templates: CLAUDE.md, deny rules for secrets, a read-only reviewer agent, and the skills `/spec`, `/lesson`, `/commit-push-pr`, `/techdebt` and `/kpi-board`. Optional hooks are in `examples/` |
| [`starter-kit/boards/`](starter-kit/boards/README.md) | `boards.py`: one local status page for all your projects, refreshed by a plain script that uses no tokens |
| [`eval/`](eval/) | The with-and-without A/B test and its results |
| [`tests/`](tests/) | Offline tests for the installer, hooks and scripts, run by CI |
| [`board/`](board/) | An example of `/kpi-board` output: this project's readiness board, self-assessed by Claude against the rubric in `board.json` |

## Use what Anthropic ships

The kit doesn't rebuild what Anthropic already maintains. It points you to the official plugins for CLAUDE.md upkeep, hooks, security checks and PR review, and to `/install-github-app` for Claude on GitHub. See [`starter-kit/README.md`](starter-kit/README.md#add-anthropics-official-plugins-too), and [`knowledge.md` §3.10](knowledge.md#310-use-what-anthropic-already-ships) for how each compares with the kit, with sources.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md). Checks run as early as they can: in Claude's session (hooks), at commit (a pre-commit hook) and in CI. Security reports: [`SECURITY.md`](SECURITY.md).

## Keeping it current

Claude Code changes weekly. Before relying on a version-specific detail, run `/doctor` and check the linked docs page. The original talk is [Claude Code best practices | Code w/ Claude](https://www.youtube.com/watch?v=gv0WHhKelSE) on Anthropic's YouTube channel. This repo summarises it in `knowledge.md` rather than reproducing it.

## Licence and trademarks

- Code (scripts, the starter kit, tests and the eval) is under the [MIT licence](LICENSE).
- Writing and images (the Markdown docs and `assets/`) are under [CC BY 4.0](LICENSE-docs).
- Quotations from talks, posts, docs and papers remain their authors' copyright and are not covered by these licences.

prompter is an independent community project. It is not affiliated with, endorsed by or sponsored by Anthropic. "Claude" and "Claude Code" are trademarks of Anthropic, PBC, used here only to describe what this project works with.
