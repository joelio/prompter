# prompter

Docs and a starter kit for working with Claude Code. This repo uses its own kit.

## Commands
- `tests/run.sh`: all offline checks (installer, hooks, scripts, docs, citations). Runs in seconds, needs `jq`, `python3` with PyYAML, `zip`.
- `eval/run.sh 5 haiku`: the A/B eval. It calls Claude and costs money (about $0.25), so run it only when asked. Don't edit `eval/run.sh` while it's running: bash reads the script as it goes.
- `python3 eval/summarise.py`: rewrites the results tables in README.md and eval/README.md from `eval/results/runs.csv`.

## Conventions
- Every factual claim cites a source tag defined in knowledge.md §5 (`**[D1]**` etc.). `tests/check_docs.py` fails on undefined tags and broken relative links.
- British English, plain words, short sentences.
- Skill descriptions stay under 200 characters so the skills upload to claude.ai too.
- Each tip should say how it applies on every surface (CLI, desktop, IDE, web, claude.ai chat). See surfaces.md.

## Gotchas
- Don't add transcripts or captions of other people's talks; summarise and link the official upload instead.
- Don't commit `__pycache__/`: compiled files embed the local path.
- `board/board.json` scores change only with evidence; run `python3 starter-kit/template/.claude/skills/kpi-board/board.py board/board.json` after editing it.
