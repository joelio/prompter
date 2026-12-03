# Use it wherever you use Claude

Claude Code runs the same engine in the terminal, the desktop app, VS Code, JetBrains and the browser ([platforms](https://code.claude.com/docs/en/platforms)). Local surfaces share one configuration: a CLAUDE.md or skill you add in the terminal also works in the desktop app and your IDE. Cloud sessions are different. They start from a fresh clone of your repo, so **only what you commit reaches them** ([cloud environments](https://code.claude.com/docs/en/cloud-environments#what-carries-over-from-your-setup)).

If you use Claude in chat at claude.ai and not Claude Code, the same ideas still apply through Projects and Skills. See [the last section](#in-claudeai-chat).

## Who can use what

| Surface | Plans | Source |
|---|---|---|
| Claude Code: terminal, desktop app, IDEs | Pro, Max, Ultra, Team, Enterprise (or an API key or cloud provider) | [feature availability](https://code.claude.com/docs/en/feature-availability) |
| Claude Code on the web and mobile (cloud sessions) | Pro, Max, Ultra, Team; Enterprise with a premium or Chat + Claude Code seat. Needs GitHub for your repo | [cloud sessions](https://code.claude.com/docs/en/claude-code-on-the-web) |
| claude.ai Projects | Every plan, including Free (Free allows five projects) | [projects](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects) |
| claude.ai Skills | Every plan, including Free, with code execution turned on. Team and Enterprise owners can turn uploads off | [skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude) |

## Install the kit on your surface

`install.sh` is a bash script, so on Windows run it in WSL or Git Bash.

| You use… | Install the kit | Run its skills |
|---|---|---|
| **Terminal (CLI)** | `git clone https://github.com/joelio/prompter.git`, then `prompter/starter-kit/install.sh /path/to/project` | Type `/spec`, `/lesson`, `/kpi-board` and so on |
| **JetBrains** | The plugin runs the `claude` CLI in the IDE's terminal, so install the CLI and follow the terminal row ([JetBrains](https://code.claude.com/docs/en/jetbrains)) | As in the terminal |
| **Desktop app (Code tab)** | In a local session, open the terminal (**Ctrl+\`**) and run the terminal row's commands. Or ask Claude: *"Clone https://github.com/joelio/prompter.git into a temporary folder, run its `starter-kit/install.sh` on this project with `--dry-run`, show me the output, then run it for real."* | Type `/`, or **+** > **Slash commands** ([desktop](https://code.claude.com/docs/en/desktop#use-skills)) |
| **VS Code** | Run the terminal row's commands in the integrated terminal. The extension bundles its own copy of Claude Code but doesn't put `claude` on your `PATH`, so install the CLI too if you want `claude …` commands there ([VS Code](https://code.claude.com/docs/en/vs-code)) | Type `/` in the Claude panel |
| **Web (claude.ai/code) and mobile** | Easiest: install on any machine and **commit** `CLAUDE.md` and `.claude/`. Cloud sessions clone it. With no local machine: start a cloud session with both your repo and `joelio/prompter` attached, then ask Claude to run `starter-kit/install.sh` on your repo and push a branch. A session can only reach the repos attached to it ([GitHub proxy](https://code.claude.com/docs/en/cloud-environments#github-proxy)). We haven't tested this route yet | Type `/` as usual |
| **claude.ai chat** | No repo, so no install | Upload the skills as ZIPs ([below](#in-claudeai-chat)) |

## Terminal habits and their equivalents

The playbook's keys and commands are written for the terminal. Elsewhere:

| In the terminal | Desktop app | VS Code | Web |
|---|---|---|---|
| `Shift+Tab` to change permission mode | The mode selector under the prompt box (`Shift+Tab` doesn't cycle here) | The mode indicator, or `/plan` | The mode menu: Accept edits, Plan or Auto |
| `Esc` to stop | `Esc` or the stop button | `Esc` | The stop button |
| `!<command>` to run a shell command | The integrated terminal (local sessions only) | Not available; use the integrated terminal | Ask Claude to run it |
| `claude plugin install …` | **+** > **Add plugins** | `/plugins` | [claude.ai/customize/plugins](https://claude.ai/customize/plugins) |
| `claude -p`, `--max-turns`, `dontAsk` | CLI only | CLI only | Cloud scheduled tasks (`/schedule`) instead |

Sources: [desktop](https://code.claude.com/docs/en/desktop), [VS Code](https://code.claude.com/docs/en/vs-code), [installing plugins](https://code.claude.com/docs/en/plugins/install), [permission modes](https://code.claude.com/docs/en/permission-modes).

## What reaches a cloud session

| Kit piece | Local surfaces | Cloud session | How to get it there |
|---|---|---|---|
| `CLAUDE.md`, `.claude/rules/` | Yes | Yes | Commit it |
| `.claude/skills/`, `.claude/agents/` | Yes | Yes | Commit it |
| Deny rules and hooks in `.claude/settings.json` | Yes | Yes, when the session has one repo | Commit it |
| `.mcp.json` servers | Yes | Yes, when the session has one repo | `claude mcp add --scope project`, then commit |
| `~/.claude/CLAUDE.md` (personal) | Yes | No | A cloud environment **setup script** can write it |
| `~/.claude/skills/` (personal) | Yes | No | Enable the skill on your claude.ai account (Customize > Skills). Cloud sessions load those automatically |
| Plugins in your user settings | Yes | No | Add them at [claude.ai/customize/plugins](https://claude.ai/customize/plugins) |
| `examples/user-settings.json` (notifications, `autoMode`) | Yes | No | Machine-specific by design |

A cloud thread inside a claude.ai Project loads less: it starts without the repo's hooks, permission rules and `.mcp.json` servers ([cloud environments](https://code.claude.com/docs/en/cloud-environments#what-carries-over-from-your-setup)). The kit's `/commit-push-pr` uses `gh pr`, which cloud sessions block; the skill tells Claude to use the built-in GitHub tools or `gh api` there ([GitHub proxy](https://code.claude.com/docs/en/cloud-environments#github-proxy)).

Sources: [cloud environments](https://code.claude.com/docs/en/cloud-environments#what-carries-over-from-your-setup), [skills in cloud sessions](https://code.claude.com/docs/en/skills#use-skills-in-cowork-and-cloud-sessions), [installing plugins](https://code.claude.com/docs/en/plugins/install).

**Rule of thumb:** anything the team needs goes in the repo. Anything personal goes in your claude.ai account. That syncs to cloud sessions and to terminal sessions signed in with claude.ai ([synced skills](https://code.claude.com/docs/en/skills#skills-synced-from-claudeai)).

## The four habits on each surface

| Habit | Terminal, desktop, IDE | Web | claude.ai chat |
|---|---|---|---|
| Give it a check | Test command in CLAUDE.md; a Stop hook to enforce it | The same: committed hooks run in the cloud | Ask for a test or worked example, and paste the results back |
| Tell it only what it can't see | Short CLAUDE.md | Committed CLAUDE.md | Short project instructions; upload only the documents that matter |
| Make every mistake permanent | `/lesson` | `/lesson`, then commit the change | Edit the project instructions, or turn a repeated procedure into a skill |
| Stop early, reset quickly | `Esc`, `/rewind`, `/clear` | Stop the turn; `/clear`, `/compact` and **Rewind to here** work in cloud sessions | Edit your message, or start a new chat |

The habits and their sources are in [`knowledge.md` §1](knowledge.md#1-what-hasnt-changed-in-18-months); the claude.ai column follows the [personalisation guide](https://support.claude.com/en/articles/10185728-understanding-claude-s-personalization-features).

## Long-running work and the KPI board

| Need | Where it runs |
|---|---|
| A check-in every few minutes while you work | `/loop 10m /kpi-board refresh` in a Claude Code session ([scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks)). Each run uses tokens, so keep it short |
| A status page on a timer, with no tokens | [`boards.py`](starter-kit/boards/README.md) in a terminal on macOS or Linux |
| A recurring job on your machine | Desktop scheduled tasks ([docs](https://code.claude.com/docs/en/desktop-scheduled-tasks)) |
| A recurring job in the cloud, with your computer off | `/schedule` creates a cloud scheduled task, in research preview; presets start at hourly ([docs](https://code.claude.com/docs/en/routines)) |
| The board as a live page | Needs the Artifact tool: the CLI or desktop app, signed in to claude.ai on a paid plan, on Anthropic's API, with artifacts turned on for your organisation ([artifacts](https://code.claude.com/docs/en/artifacts#availability)). Otherwise the board is `.claude/board/BOARD.md` |

## In claude.ai chat
No repo means no CLAUDE.md, hooks or deny rules, but the habits carry over ([projects](https://support.claude.com/en/articles/9519177-how-can-i-create-and-manage-projects), [personalisation](https://support.claude.com/en/articles/10185728-understanding-claude-s-personalization-features), [skills](https://support.claude.com/en/articles/12512180-use-skills-in-claude)):

| Claude Code | claude.ai chat |
|---|---|
| `CLAUDE.md` | **Project instructions**: short, with only what Claude can't infer |
| Files in the repo | **Project knowledge**: upload the few documents that matter |
| `~/.claude/CLAUDE.md` | **Instructions** in Settings, which apply to every chat |
| Skills in `.claude/skills/` | **Skills**: Customize > Skills > **+** > **Create skill** > **Upload a skill** (needs code execution on) |
| MCP servers | **Connectors** |
| Deny rules | Nothing equivalent. Keep secrets out of chats and project knowledge |

To use the kit's skills in chat, build the ZIPs and upload them:

```bash
starter-kit/package-skills.sh            # writes dist/skills/spec.zip and dist/skills/kpi-board.zip
```

The script removes the Claude Code-only frontmatter fields (`argument-hint`, `disable-model-invocation`), because claude.ai rejects an upload that has them ([skill frontmatter outside Claude Code](https://code.claude.com/docs/en/skills#using-skill-frontmatter-outside-claude-code)). The tests check the packaged files against the six allowed fields.

Chat has no `/` commands. Ask for the skill by name, for example *"Use the spec skill: I want to build …"*, or let Claude pick it up when your request matches its description. `spec` works in chat. `kpi-board` works with a `board.json` file you keep, and shows the board as a table; the live dashboard page needs Claude Code. `/commit-push-pr`, `/techdebt` and `/lesson` need a repo, so they're Claude Code only. claude.ai limits a skill's description to 200 characters ([creating skills](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)), and the kit's tests check that too.

*Checked against the docs on 30 November 2026.*
