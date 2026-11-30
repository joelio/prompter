# Contributing

Fixes and improvements are welcome, especially corrections when Claude Code changes.

## Before you start
You need `bash`, `git`, `jq`, `shellcheck`, `zip` and `python3` with PyYAML (`python3 -m pip install pyyaml`). On Windows, use WSL or Git Bash.

Turn on the pre-commit hook once per clone:

```bash
git config core.hooksPath .githooks
```

## Checks run as early as they can
1. **While Claude works in this repo:** `.claude/settings.json` runs shellcheck after each script edit, and `tests/run.sh` before Claude can finish. If the tools above are missing, the Stop hook keeps Claude working, so install them first.
2. **At commit:** the pre-commit hook runs shellcheck and `tests/run.sh`.
3. **In CI:** the same tests on every push and pull request, plus a weekly check of external links.

`tests/run.sh` checks the installer, hooks, scripts, skill frontmatter, source tags, citation coverage and relative links. It runs offline in a few seconds.

## Rules for the docs
- Every factual claim carries a source tag defined in `knowledge.md` §5, such as `[D1]`. The tests fail on an undefined tag or a section with no source.
- Say how a tip applies on each surface (terminal, desktop app, IDE, web, claude.ai chat), or that it doesn't. See `surfaces.md`.
- Plain British English and short sentences.
- Don't add transcripts or captions of other people's talks. Summarise them and link the official upload.

## The eval
`eval/run.sh` calls Claude and costs money (about $0.25 for 5 repetitions on Haiku). Your runs append to `eval/results/runs.csv`, and `python3 eval/summarise.py` then rewrites the README tables, so only commit results you intend to publish.

## Reviewing pull requests safely
Checking out a pull request and opening Claude Code in it runs that branch's `tests/run.sh`, through the Stop hook and the pre-commit hook. Read changes to `tests/`, `.claude/`, `.githooks/` and `eval/` on GitHub before you check them out.
