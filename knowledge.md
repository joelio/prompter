# Working with Claude Code: distilled knowledge (updated November 2026)

The starting point is Boris Cherny's May 2025 talk [T]. Boris created Claude Code at Anthropic. It's checked against everything he and Anthropic have published since, up to the current official docs. Every claim carries a source tag; the full list is at the end. For the hands-on version, see **`playbook.md`** and **`starter-kit/`**.

> **How to read the dates.** The talk is from **May 2025** [T]. Boris's own updates are from **January 2026** [B1, B2] and **May–June 2026** [B3, B4]. The official docs were fetched on **28 November 2026** [D1–D10] and rechecked for version-dependent claims on **30 November 2026**; the plugin and Actions docs were fetched on **30 November 2026** [U1–U4]. Independent studies are tagged [R1–R3]. Where they disagree, the newest source wins, and the disagreement is noted.

**In short**
- Give Claude a check it can run. This matters more than anything else [D1, B1, B3].
- Write down only what Claude can't find in the repo, and keep CLAUDE.md short. Research in 2026 found that bloated or generated files add cost [D1, R1].
- Instructions are suggestions; hooks and deny rules are guarantees. Use guarantees for "always" and "never" [D1, E].
- Turn every repeated correction into a lasting fix: a CLAUDE.md line, a rule, a skill or a hook [B3].
- Before building your own, check what Anthropic already ships in its plugin marketplace [U1].

---

## 1. What hasn't changed in 18 months

Four ideas run through every source, from the 2025 talk to the 2026 docs:

1. **Give Claude a way to check its own work.** This is the single biggest lever on quality.
   - In the talk, two or three self-checked iterations got a UI to "almost perfect" [T].
   - Boris in January 2026: a feedback loop will "2–3x the quality of the final result" [B1].
   - The docs: if Claude has nothing to run, "that makes you the test suite" [D1].
   - Boris in June 2026 sharpened what this means: *"can the agent run the thing?"*, not just unit tests and lint [B3].
2. **Tell Claude what it can't see, and nothing else.** The talk said "give it more context" [T]. The 2026 position is narrower: only write down what Claude couldn't find by reading the repo, or would waste time rediscovering each session [D1, D2]. Boris and Cat Wu now call themselves "context minimalists" [B3].
3. **Ask for the outcome, not the procedure.** The model already knows git, `gh` and how to read `--help` output [T, D1]. Writing out the steps adds nothing.
4. **Turn every repeated correction into something permanent.**
   - In the talk this was the `#` memory key [T].
   - In January 2026 the team's habit was ending corrections with "update your CLAUDE.md so you don't make that mistake again" [B2].
   - By June 2026 Boris called it "the most important idea": when Claude makes a mistake, don't just correct it; have it write the lesson into CLAUDE.md or a skill [B3].

---

## 2. What has changed (timeline)

**In short:** planning moved from a fixed step to a choice, permissions moved to auto mode with deny rules for hard limits, commands became skills, and CLAUDE.md got shorter. Read across a row to see how one topic changed.

| Topic | May 2025 talk [T] | Jan 2026 (Boris) [B1, B2] | Jun 2026 (Boris) [B3, B4] | Nov 2026 docs [D1–D10] |
|---|---|---|---|---|
| **Planning** | "Before you write code, make a plan", just by asking | Most sessions start in Plan mode (Shift+Tab twice). Iterate on the plan, then auto-accept. "A good plan is really important" [B1]. Around then he said about 80% of his sessions started in plan mode [B5]. Re-plan when things go sideways; have a second Claude review the plan [B2]. | **No longer uses plan mode.** Models from Opus 4.6/4.7 onwards "don't actually need a planning step"; some people still like the plan as an artefact [B3] | Plan mode still exists [D7]. Docs favour a spec: "interview me until you could write the spec, then write it to SPEC.md", then build in a fresh session [D1] |
| **Permissions** | Manual approval, with allow-lists; Shift+Tab auto-accepts edits | Pre-allow safe commands via `/permissions`, checked in; not `--dangerously-skip-permissions` [B1] | **Auto mode for everything.** A classifier model checks each action; Anthropic considers this safer than humans skimming prompts they approve 99% of the time [B3] | Auto mode is the **default** for terminal and VS Code (v2.1.283+); `claude -p` and the Agent SDK still start in `default` mode. `deny` rules hold in every mode, so "never" rules belong there [D1] |
| **Memory** | `#` key saves to CLAUDE.md | Shared CLAUDE.md that the team updates several times a week; tag Claude on PRs to add lessons [B1] | Write every mistake into CLAUDE.md or a skill [B3] | `#` is gone from the input shortcuts [D6]. **Auto memory** writes notes for you; CLAUDE.md stays under 200 lines [D2] |
| **What goes in CLAUDE.md** | Commands, MCP tools, architecture, key files, style guide | Every incorrect behaviour Claude showed [B1] | Minimal [B3] | **Only** what Claude can't find itself. "Describe your architecture and file layout" is explicitly listed as advice to *stop* following [D1] |
| **Reusable workflows** | Slash commands in `.claude/commands/` | Slash commands for every inner-loop task, using inline bash to pre-compute context [B1]. Turn anything you do more than once a day into a skill [B2] | — | Commands have been **merged into skills** (`.claude/skills/<name>/SKILL.md`). Old command files still work [D4] |
| **Enforcement** | Enterprise policy allow/block lists | PostToolUse formatter hook; Stop hook for verification [B1] | — | Clear split: *guidelines* go in prompts, CLAUDE.md and skills; *guarantees* go in hooks, deny rules and managed settings [D1, D11] |
| **Effort and thinking** | — | "Opus 4.5 with thinking for everything" [B1] | — | The **`/effort`** level controls how hard Claude thinks. "Think hard" is ordinary text and won't raise it; `ultrathink` still works for a single turn [D1] |
| **Parallel work** | Power users: tmux plus several checkouts or worktrees | 5 terminal sessions plus 5–10 web sessions [B1]. Worktrees are "the single biggest productivity unlock" [B2] | One tab with **agent view**; the desktop app manages worktrees; about half his work is done from his phone via Remote Control [B3] | `claude -w <name>`, `.worktreeinclude`, `/batch`, `claude agents` [D1] |
| **Automation** | `claude -p` as a Unix tool | Stop hooks and the ralph-wiggum plugin (now `ralph-loop`) for long tasks [B1] | **Loops** (`/loop`) and **routines**: "I don't talk to an agent anymore. I talk to a loop" [B3]. Dozens of loops: PR babysitting, CI health, feedback clustering [B4] | `/loop`, `/schedule` cloud tasks, `/goal`, and `claude -p --bare` for scripts [D1, D9] |
| **Subagents** | — | "use subagents" to throw more compute at a problem [B2] | "Armies of agents" [B3] | Subagents give you parallelism or a fresh reviewer, **"not a smarter answer"**, and they cost tokens [D1] |

**How to reconcile the plan-mode disagreement.** Plan or spec first when *you* don't yet know what you want, when the change is large or risky, or when someone else must approve the approach [D1, B2]. Otherwise, a clear prompt plus a check plus auto mode is how Anthropic's own team works now [B3].

---

## 3. Current principles, with sources

**In short:** 3.1–3.3 cover where instructions go, 3.4 how Claude checks its work, 3.5–3.6 prompting and steering, 3.7 unattended runs, 3.8 context, 3.9 the research, and 3.10 Anthropic's own plugins.

### 3.1 Two kinds of instruction: suggestions and guarantees
Every instruction is one of two kinds [D1]:
- **Non-deterministic: Claude decides.** This covers your prompt, CLAUDE.md and skills. Claude usually follows them, with no guarantee.
- **Deterministic: Claude Code enforces.** This covers hooks, deny rules, the sandbox in strict mode, managed settings, `--max-turns` and `--max-budget-usd`, CI and branch protection.

Two rules of thumb follow:
- "If you keep adding emphasis to a CLAUDE.md line and Claude still misses it, that's a sign the line belongs in a hook" [D1].
- "If you have hooks for things that are only preferences, delete them" [D1]. Keep the enforced set small: "If you ever find yourself at forty of them, most are probably preferences" [D1].

Project settings, including deny rules and hooks, load from the session's primary working directory. Start Claude Code at the repo root, or the committed `.claude/settings.json` isn't read [D1].

Some ways a "never" instruction can fail: in a long session, in an ambiguous situation, or when a file Claude reads contains a prompt injection [D11].

### 3.2 Tell Claude what it can't see
**Test before writing anything down:** (1) Could Claude find this by reading the code? (2) Would it actually go and look? If both answers are yes, leave it out [D1].

**What belongs in CLAUDE.md** [D1, D2]:
- The exact commands for test, typecheck, lint and **running a single test file**
- Places where the code is misleading (an old pattern everywhere that new code must not copy, or a directory that looks unused but isn't)
- Decisions that aren't in the repo (which error helper, how deploys work, what needs migration review)
- Anything you've had to correct twice

**Size and form** [D2, D11]:
- Under 200 lines. Use headers and bullets.
- Make instructions concrete enough to check: "Run `npm test` before committing", not "Test your changes".
- Give the reason behind a constraint. Claude generalises from the explanation [D10].
- Give the file an owner and review changes to it like code [D11].

**Mechanics** [D2]:
- `CLAUDE.local.md` is for personal notes; add it to `.gitignore`.
- `@path` imports organise the file but don't reduce its context cost.
- Block-level `<!-- HTML comments -->` are stripped before loading, so they're free notes for human maintainers.
- The root CLAUDE.md is re-read after `/compact`. Instructions given only in conversation can be lost.
- `AGENTS.md` is read when no CLAUDE.md exists. If both tools need it, put `@AGENTS.md` at the top of CLAUDE.md.

**Tools** [D1, D2]:
- `/init` drafts a CLAUDE.md. Most of the work after that is deleting lines.
- `/doctor` suggests cuts.
- `/doctor prompt-audit` flags instructions written for older models, references to missing files and contradictions.
- `/context all` confirms what actually loaded.

### 3.3 Put each instruction where it costs least

| Put it in… | When | Context cost |
|---|---|---|
| **CLAUDE.md** (root) | Facts every session needs | Every request [D3] |
| **Subfolder CLAUDE.md** | Conventions for one folder | Only when Claude works there [D11] |
| **`.claude/rules/*.md` with `paths:`** | Cross-cutting rules for certain files ("migrations are append-only") | Only when matching files are touched [D2, D11] |
| **Skill** (`.claude/skills/<name>/SKILL.md`) | Procedures, runbooks, reference material, anything you type more than once | Description only, until used [D3, D4] |
| **Subagent** (`.claude/agents/<name>.md`) | Side tasks with noisy output, parallel work, reviewers that can only read | Runs in its own context [D3, D10] |
| **Hook** (`settings.json`) | Must happen every time, with no judgement needed | None, unless it returns output [D3] |
| **Permission deny rule or sandbox** | Must never happen | None [D1] |
| **Output style** | How Claude responds (tone, length, a role that isn't coding) | Every request. It *replaces* the default coding instructions unless you set `keep-coding-instructions: true` [D11] |
| **MCP server** | A system with no CLI (Notion, Slack…) | Tool names on every request, so switch off ones you don't use [D1] |

**When to add each, in roughly this order** [D3]:
1. Claude gets something wrong twice → CLAUDE.md
2. You type the same opening prompt repeatedly → a skill you invoke yourself
3. You paste the same playbook a third time → a skill
4. You keep copying data from a browser tab → MCP
5. Claude reads many files to find a symbol → a code-intelligence (LSP) plugin
6. Side output floods the conversation → a subagent
7. Something must always happen → a hook
8. A second repo needs the same setup → a plugin

**Skill details** [D4]:
- Set `disable-model-invocation: true` for anything with side effects (release, deploy), so it only runs when you type `/name`.
- A line like `` !`git status` `` in a skill runs before Claude reads it, so the skill arrives with live context. Boris's `/commit-push-pr` works this way [B1, D4].
- `$ARGUMENTS` passes in whatever you type after the command name.
- If a project or personal skill named `verify` or `simplify` exists, Claude runs it right before each commit, except for changes that only touch docs or tests. This needs v2.1.286 or later, and doesn't happen if the skill has `disable-model-invocation: true` [D4].

### 3.4 Give Claude a check to run
Options, from loosest to strictest [D1]:
1. **In the prompt:** "run the auth tests after, and keep going until they pass"
2. **`/goal`:** a separate model checks your condition after every turn. Most useful for long background runs [D9].
3. **A `Stop` hook:** your script runs whenever Claude tries to finish, and exit code 2 sends it back to work. The harness enforces this. If the hook blocks eight times in a row with no tool call from Claude in between, Claude Code lets the turn end with a warning [D1, D5]. Leave enough `--max-turns` headroom in unattended runs, because each block costs turns [E].
4. **An independent reviewer:** `/code-review` runs in a fresh subagent that never saw the conversation, or you can use a second session [D1].

Some further points:
- **Always ask for evidence:** the command Claude ran and its output, or the screenshot. "'All tests pass' on its own tells you very little" [D1].
- **Verification means running the actual thing:** a CLI, a browser (the Chrome extension), the iOS or Android simulator, or a desktop app via computer use [B1, B3]. `/verify` builds and runs the app. `/run-skill-generator` records how to launch *your* project so `/run` and `/verify` don't have to rediscover it [D4].
- **When reviewing against a spec, add "skip style".** A reviewer asked to find problems always finds something, and fixing everything leads to over-engineering [D1].
- **Don't let Claude overfit to the tests:** ask for a general solution and to be told if a test is wrong, rather than hard-coding to pass [D10].

### 3.5 Prompting in 2026
- **Be specific about the symptom, the location and what "done" looks like** [D1]. For example: "login fails after session timeout. Look at token refresh in src/auth/, write a failing test that reproduces it, then fix it."
- **Name the pattern to copy and the constraints:** "follow HotDogWidget.php… no new libraries" [D1].
- **Hand over the real thing instead of describing it:** `@file`, a pasted screenshot, or `cat error.log | claude -p "…"` [D1].
- **Say "be ambitious"** when you want the full version. Otherwise Claude builds the smallest thing that satisfies the request [D1, D10].
- **Don't rely on magic words.** "Think step by step" and "be thorough" don't raise effort; use `/effort`. ALL-CAPS "IMPORTANT" makes Claude over-apply rules [D1].
- **Don't say "keep going, don't be lazy."** That causes over-work. Give Claude a check to pass instead [D1].
- **Prompts from the team** [B2]:
  - "Grill me on these changes and don't make a PR until I pass your test."
  - "Prove to me this works", with Claude diffing behaviour between main and the branch.
  - "Knowing everything you know now, scrap this and implement the elegant solution."
  - Paste a bug thread and just say "fix".
- **Use voice dictation.** You speak about 3x faster than you type, and the prompts come out more detailed [T, B2].

### 3.6 Steering a session
- **Watch the first minute.** Press `Esc` as soon as Claude drifts; nothing is lost [D1, T].
- `/rewind` (or Esc Esc) rolls back code and/or conversation. Checkpoints only cover files edited with Claude's own file tools, not changes made via Bash [D1].
- **After two failed corrections, `/clear`** and write one better prompt. A third correction adds to a conversation that already holds two failures [D1].
- **`/clear` between unrelated tasks.** It costs nothing and keeps the context focused [D1].
- **Other tools** [D1, D6]: `/compact <focus>`, `/btw` for side questions, `/rename` + `claude --resume <name>`, `/usage` for where your tokens went, `Ctrl+O` for the transcript, `Ctrl+B` to send a command to the background, `Ctrl+G` to edit the prompt in your editor.
- **Effort** [D1]: `low` for rapid back-and-forth; `medium` (the default) for most work; `high`/`xhigh` for bugs in code you didn't write, flaky tests or schema changes; `max` for unattended hard problems only.

### 3.7 Running Claude unattended: five questions [D1]
1. Does it know what done looks like? (a goal, a spec, a failing test)
2. Can it check its own work? (tests, a Stop hook, a review step)
3. What may it touch? (deny rules, `dontAsk`, the sandbox, a worktree, one branch)
4. What stops it? (`--max-turns`, `--max-budget-usd`, a spend limit)
5. Where does the result go, and who signs off? (a PR, plus a person approving the merge)

Some further points:
- For cloud scheduled tasks, protect `main` with a branch rule the task can't bypass, and watch the first few runs [D1].
- For scripts, combine `claude --bare -p` + `--allowedTools` + `--permission-mode dontAsk` + `--max-turns`. Try three files first, then the rest [D1].
- Boris's loops: PR babysitting (fixing CI, auto-rebasing), keeping CI healthy (flaky tests), and clustering feedback every 30 minutes [B4].

### 3.8 Context engineering in brief
Anthropic's essay on context engineering [D12] makes these points:
- Context is a finite "attention budget" that degrades as it grows ("context rot").
- Aim for "the smallest possible set of high-signal tokens".
- Pitch instructions at the right altitude: not brittle if/else rules, not vague.
- Prefer a few diverse, typical examples over a long list of edge cases.
- Keep the toolset minimal and unambiguous.
- Load context just in time (paths, queries) rather than all up front.
- For long tasks, use compaction, structured notes (NOTES.md, todo lists) and subagents that return 1–2k-token summaries.
- "Do the simplest thing that works."

---

### 3.9 What independent research says about context files (2026)
Three studies tested whether CLAUDE.md or AGENTS.md files help coding agents. They agree more than the headlines suggest.

| Study | What they did | What they found |
|---|---|---|
| Gloaguen et al., ETH Zurich, Feb 2026, revised Sep 2026 [R1] | 4 agents (including Claude Code with Sonnet 4.5) on SWE-bench Lite and 138 real issues from repos that have context files | LLM-generated files cut success slightly (−0.5 to −2 points) and raised cost by over 20%. Hand-written files gave about +2.4 points on average, which wasn't statistically significant (p = 0.21), and didn't help Claude Code. The authors conclude that context files don't generally improve success. Agents did follow the instructions: when a file named a tool such as `uv`, it was used 1.6 times per task, against under 0.01 times when it wasn't named. Repository overviews didn't help agents find the right files faster |
| Lulla et al., Jan 2026 [R2] | 124 real pull requests across 10 repos, run with and without AGENTS.md | With the file, median runtime fell 28.6% and output tokens fell 16.6%, and tasks were completed about as often |
| Khatri, REALM workshop at EMNLP 2026 [R3] | Claude Code and Codex, 17 real tasks, 288 graded runs | No measurable change in correctness (bounded to within 10–15 points). The gain was in process: where the file warned that the full test suite was slow, Claude Code ran it blind less often (3.67 runs per task without the file, 2.44 with it, 1.67 with a retrieval-style split) and wall-clock time fell about 24% |

**What to take from this:**
- Agents do what context files say. That's the risk as well as the benefit: every needless instruction costs steps and tokens [R1].
- Don't commit `/init` output as it stands. A generated file mostly repeats the README [R1]. Keep only what Claude can't find by itself, which is also what the official docs say [D1, D2].
- Don't add a directory tour. It didn't help agents find files [R1].
- Expect a context file to change process (the right commands, fewer wasted runs, team rules followed) more than raw pass rate [R2, R3]. For things that must happen every time, use a hook or a permission rule: those are enforced, and instructions aren't [D1, D5].
- This repo's own A/B test [E] (64 runs on Haiku and Sonnet) agrees. A deny rule stopped every attempt to read `.env` (8 of 8; 0 of 8 without it). A 9-line CLAUDE.md with facts Claude couldn't see turned 0 of 16 passes into 16 of 16. A Stop hook alone rescued the bug fix in 6 of 8 runs, but used about twice the turns, and both failures ran out of turns. Use CLAUDE.md for the everyday case and the hook as the backstop, and leave turn headroom.

### 3.10 Use what Anthropic already ships
Before writing your own skill, hook or workflow, check the official plugin marketplace, `claude-plugins-official` [U1]. Claude Code adds it on first interactive start [U2].

| Need | Upstream | Install |
|---|---|---|
| Commit, push and open a PR | `commit-commands` (`/commit`, `/commit-push-pr`, `/clean_gone`) | `/plugin install commit-commands@claude-plugins-official` |
| Keep CLAUDE.md current | `claude-md-management` (`/revise-claude-md`, plus a skill that audits CLAUDE.md quality) | `/plugin install claude-md-management@claude-plugins-official` |
| Turn a repeated mistake into a hook | `hookify` | `/plugin install hookify@claude-plugins-official` |
| Security checks on Claude's edits | `security-guidance` (pattern warnings on edit, a diff review on Stop) | `/plugin install security-guidance@claude-plugins-official` |
| PR review | built-in `/code-review`; the `code-review` and `pr-review-toolkit` plugins | `/plugin install pr-review-toolkit@claude-plugins-official` |
| Suggestions for hooks, skills and MCP servers to add | `claude-code-setup` | `/plugin install claude-code-setup@claude-plugins-official` |
| A shareable project status page | `project-artifact` (needs a claude.ai login) | `/plugin install project-artifact@claude-plugins-official` |
| Claude in GitHub (`@claude` on PRs and issues, CI review) | `anthropics/claude-code-action@v1` | `/install-github-app` in Claude Code [U3] |

To turn a plugin on for everyone in a repo, install it with `--scope project`. That writes `enabledPlugins` to `.claude/settings.json`, which you commit. Each collaborator still runs `claude plugin install <name>@claude-plugins-official --scope project` once per clone [U2].

The starter kit keeps its own versions only where they add something. Its `/commit-push-pr` stages only the files that belong to the change, leaves `git push` to ask for approval, puts how the change was verified in the PR body, and updates an existing PR instead of opening a second one. The upstream command pre-approves `git push` and loads the whole diff into context [U1]. The kit's `/lesson` routes a correction to a rule, skill or hook, where upstream `/revise-claude-md` writes to CLAUDE.md or `.claude.local.md` [U1].

## 4. The original talk, annotated
✅ still holds · 🔄 changed · ❌ gone. Each line was checked against the docs on 30 November 2026.

- ✅ **Start new users on codebase Q&A, not edits.** It teaches prompting and shows where the limits are. Anthropic onboarding went from 2–3 weeks to 2–3 days [T]. By 2026, new joiners at Anthropic "don't ask people questions… they ask Claude" [B3].
- ✅ **No indexing; the code stays local.** Search happens just in time with glob and grep [T, D12].
- ✅ **Git archaeology** ("why does this function have 15 args?") and "what did I ship this week?" [T]
- 🔄 **"Make a plan before writing code."** Still valid for unclear or risky work. Boris has since dropped it for most work [B3].
- ✅ **"commit, push, PR".** Now usually a skill with live git context [B1, D4].
- ✅ **Teach Claude a CLI by pointing it at `--help`** [T, D1].
- ✅ **Feedback loops** (tests, screenshots, simulator). Now *the* headline principle [D1, B1, B3].
- 🔄 **CLAUDE.md contents.** "Architectural decisions" stays; "important files" and layout go [D1].
- ✅ **Nested CLAUDE.md loads on demand.** Now joined by path-scoped rules [D2].
- 🔄 **`.claude/commands/` became skills** [D4].
- ✅ **Settings hierarchy** (project, user, managed). "Enterprise policies" are now called **managed settings** [D1].
- ✅ **Check in `.mcp.json`** so the team gets the same servers [T, B1].
- 🔄 **Shift+Tab** now cycles Manual → acceptEdits → plan → bypass/auto [D6].
- ❌ **`#` to remember.** Removed; ask Claude to update CLAUDE.md, or rely on auto memory [D2, D6].
- ✅ **`!` shell mode** puts command output into context [D6].
- ✅ **Esc is always safe; Esc Esc goes back** (now the `/rewind` menu) [D1].
- 🔄 **Ctrl+R** is now history search. The full transcript is **Ctrl+O** [D6].
- 🔄 **"Claude Code SDK"** is now the **Agent SDK**. `claude -p` is its CLI form [D8].
- 🔄 **Parallel sessions via tmux and checkouts.** Now `claude -w`, the desktop app, agent view and cloud sessions [D1, B3].
- ✅ **Bash safety** combines read-only detection, static analysis and tiered permissions [T]. Auto mode's classifier now sits on top [D1, B3].
- ✅ **Multimodal:** paste or drag images, e.g. a mock plus a way to screenshot the result [T, D7].
- 🔄 **"By the end of the year people aren't using IDEs."** Partly borne out: Boris now works through agent view, the desktop app and his phone rather than an editor [B3]. The VS Code extension remains a first-class surface [D1].

---

## 5. Sources

**Primary: the talk**
- **[T]** Boris Cherny, "Claude Code best practices | Code w/ Claude", Anthropic, May 2025: https://www.youtube.com/watch?v=gv0WHhKelSE. Summarised here, not reproduced.

**Primary: Boris Cherny, later**
- **[B1]** "My setup" thread, 2 Jan 2026 (X, @bcherny). Read via Threadreader: https://threadreaderapp.com/thread/2007179832300581177
- **[B2]** "Tips from the Claude Code team" thread, 31 Jan 2026. Original: https://www.threads.com/@boris_cherny/post/DUMZr4VElyb (only the intro and item 8 checked directly). Full text via a mirror that quotes it: https://snowan.gitbook.io/study-notes/ai/claude-code/boris-cherny-cc-tips
- **[B3]** Boris Cherny and Cat Wu, "Reflecting on a year of Claude Code", Claude YouTube channel, 8 Jun 2026: https://www.youtube.com/watch?v=Hth_tLaC2j8. Transcript read via https://ulisten.ai/channels/claude/reflecting-on-a-year-of-claude-code_Hth_tLaC2j8/transcript
- **[B4]** Boris Cherny on stage, May 2026 ("Why coding is solved"), third-party transcript: https://realalpha.app/v/SlGRN8jh2RI. Lower confidence; used only for his description of his loops.
- **[B5]** Y Combinator, "Inside Claude Code with its creator" (early 2026; undated on the source; he says he starts about 80% of sessions in plan mode): https://www.youtube.com/watch?v=PQU9o_5rHC4

**Official docs** (code.claude.com, all fetched 28 Nov 2026)
- **[D1]** Best practices: https://code.claude.com/docs/en/best-practices. The 2025 engineering blog URL https://www.anthropic.com/engineering/claude-code-best-practices now serves this same page.
- **[D2]** How Claude remembers your project (CLAUDE.md, rules, AGENTS.md, auto memory): https://code.claude.com/docs/en/memory
- **[D3]** Extend Claude Code (features overview): https://code.claude.com/docs/en/features-overview
- **[D4]** Skills: https://code.claude.com/docs/en/skills
- **[D5]** Hooks guide: https://code.claude.com/docs/en/hooks-guide
- **[D6]** Interactive mode (shortcuts): https://code.claude.com/docs/en/interactive-mode
- **[D7]** Common workflows: https://code.claude.com/docs/en/common-workflows
- **[D8]** Run Claude Code programmatically (Agent SDK, `-p`): https://code.claude.com/docs/en/headless
- **[D9]** `/goal`: https://code.claude.com/docs/en/goal
- **[D10]** Prompting best practices (Claude Platform): https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices. Subagent reference: https://code.claude.com/docs/en/sub-agents

**Anthropic, other**
- **[D11]** Michael Segner, "Steering Claude Code: when to use CLAUDE.md, skills, hooks, and subagents", Claude blog, 18 Jun 2026: https://claude.com/blog/steering-claude-code-skills-hooks-rules-subagents-and-more
- **[D12]** "Effective context engineering for AI agents", Anthropic Engineering, 29 Sep 2025: https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents

**Independent research**
- **[R1]** T. Gloaguen, N. Mündler, M. Müller, V. Raychev, M. Vechev, "Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?", arXiv:2602.11988, Feb 2026; figures here are from v3, Sep 2026: https://arxiv.org/abs/2602.11988v3
- **[R2]** J. L. Lulla, S. Mohsenimofidi, M. Galster, J. M. Zhang, S. Baltes, C. Treude, "On the Impact of AGENTS.md Files on the Efficiency of AI Coding Agents", arXiv:2601.20404, Jan 2026: https://arxiv.org/abs/2601.20404
- **[R3]** P. Khatri, "Do Context Files Help Coding Agents? A Two-Agent Ablation Study on Real Repositories", REALM workshop at EMNLP 2026: https://aclanthology.org/2026.realm-1.5/ (preprint arXiv:2607.27250; code and data at https://github.com/codeprakhar25/context-files-coding-agents)

**Anthropic upstream** (fetched 30 Nov 2026)
- **[U1]** Official plugin marketplace: https://github.com/anthropics/claude-plugins-official
- **[U2]** Install and manage plugins: https://code.claude.com/docs/en/plugins/install
- **[U3]** Claude Code GitHub Actions: https://code.claude.com/docs/en/github-actions and https://github.com/anthropics/claude-code-action
- **[U4]** Changelog (version 2.1.332, 25 Nov 2026, was current when this was written): https://code.claude.com/docs/en/changelog

**This repo**
- **[E]** `eval/`: a with-and-without A/B test of the starter kit. Method and results are in `eval/README.md`.

**Caveats**
- Boris's X posts were read through mirrors (Threadreader, Threads, and a study-notes page that quotes them), not on X directly.
- [B3] was read through a third-party transcript of the official video. [B4] relies on a third-party transcript too.
- Version-specific details in the docs (flags, version numbers) change often. Run `/doctor` and check the linked page before relying on one.
