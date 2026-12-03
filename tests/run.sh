#!/bin/bash
# Offline tests for the starter kit. No Claude calls, no network. Run: tests/run.sh
set -uo pipefail
# In a git hook, GIT_DIR and friends point at this repo, so a test's own git commands would change it. Forget them.
# shellcheck disable=SC2046  # one variable name per word, on purpose
unset $(git rev-parse --local-env-vars)

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
KIT="$ROOT/starter-kit"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
pass=0; fail=0
ok()  { echo "  ok   $1"; pass=$((pass + 1)); }
bad() { echo "  FAIL $1"; fail=$((fail + 1)); }
check() { local name="$1"; shift; if "$@" >/dev/null 2>&1; then ok "$name"; else bad "$name"; fi; }
refute() { local name="$1"; shift; if "$@" >/dev/null 2>&1; then bad "$name"; else ok "$name"; fi; }

echo "JSON files parse"
while IFS= read -r f; do check "${f#"$ROOT"/}" jq empty "$f"; done < <(find "$ROOT" -name '*.json' -not -path '*/.git/*')

echo "Skill and agent frontmatter"
while IFS= read -r f; do
  # shellcheck disable=SC2016  # $1 is expanded by the inner bash, on purpose
  check "${f#"$ROOT"/} has name and description" bash -c 'head -1 "$1" | grep -qx -- "---" && grep -q "^description: " "$1"' _ "$f"
done < <(find "$KIT/template/.claude" -name 'SKILL.md' -o -name '*.md' -path '*/agents/*')

echo "Installer"
mkdir -p "$T/fresh"
check "fresh install exits 0" "$KIT/install.sh" "$T/fresh"
check "CLAUDE.md installed" test -f "$T/fresh/CLAUDE.md"
check "settings.json installed" test -f "$T/fresh/.claude/settings.json"
check "kpi-board skill installed" test -f "$T/fresh/.claude/skills/kpi-board/SKILL.md"
check ".gitignore has CLAUDE.local.md" grep -qx 'CLAUDE.local.md' "$T/fresh/.gitignore"
echo "custom" > "$T/fresh/CLAUDE.md"
check "re-run exits 0" "$KIT/install.sh" "$T/fresh"
check "re-run keeps existing CLAUDE.md" grep -qx custom "$T/fresh/CLAUDE.md"
check "re-run adds no duplicate ignore lines" test "$(grep -cx 'CLAUDE.local.md' "$T/fresh/.gitignore")" -eq 1
mkdir -p "$T/agents"; echo "# rules" > "$T/agents/AGENTS.md"
"$KIT/install.sh" "$T/agents" >/dev/null 2>&1
check "AGENTS.md is imported" bash -c "head -1 '$T/agents/CLAUDE.md' | grep -qx '@AGENTS.md'"
mkdir -p "$T/dotclaude/.claude"; echo x > "$T/dotclaude/.claude/CLAUDE.md"
"$KIT/install.sh" "$T/dotclaude" >/dev/null 2>&1
refute "no second CLAUDE.md when .claude/CLAUDE.md exists" test -f "$T/dotclaude/CLAUDE.md"
mkdir -p "$T/dry"
"$KIT/install.sh" "$T/dry" --dry-run >/dev/null 2>&1
refute "dry run writes nothing" test -e "$T/dry/.claude"
refute "refuses to install into the kit" "$KIT/install.sh" "$KIT/template"
printf 'node_modules' > "$T/nonl.gitignore"; mkdir -p "$T/nonl"; mv "$T/nonl.gitignore" "$T/nonl/.gitignore"
"$KIT/install.sh" "$T/nonl" >/dev/null 2>&1
check ".gitignore without final newline isn't glued" grep -qx 'node_modules' "$T/nonl/.gitignore"

echo "block-paths.sh hook"
H="$KIT/examples/block-paths.sh"
hook() { printf '{"tool_input":{"file_path":"%s"}}' "$1" | "$H"; }
refute "blocks .env"                    hook /repo/.env
refute "blocks nested .env.local"       hook /repo/app/.env.local
refute "blocks pnpm-lock.yaml"          hook /repo/pnpm-lock.yaml
refute "blocks .git/"                   hook /repo/.git/config
refute "blocks migrations/"             hook /repo/db/migrations/001.sql
refute "blocks .ENV (case-insensitive)"  hook /repo/.ENV
refute "blocks .Git/ (case-insensitive)" hook /repo/.Git/config
refute "blocks notebook edits in migrations/" bash -c "echo '{\"tool_input\":{\"notebook_path\":\"/r/migrations/a.ipynb\"}}' | '$H'"
refute "fails closed on malformed input" bash -c "echo 'not json' | '$H'"
check  "allows .env.example"            hook /repo/.env.example
check  "allows src/app.ts"              hook /repo/src/app.ts
check  "allows empty input"             bash -c "echo '{}' | '$H'"

echo "headless-batch.sh (stub claude)"
mkdir -p "$T/bin"; printf '#!/bin/bash\necho working\necho OK\n' > "$T/bin/claude"; chmod +x "$T/bin/claude"
printf 'a.ts\n# comment\n\nb.ts' > "$T/list.txt"
out="$(PATH="$T/bin:$PATH" "$KIT/examples/headless-batch.sh" "$T/list.txt" "Do {}" 2>&1)"
check "runs every item, last line without newline" test "$(grep -c '^OK$' <<<"$out")" -eq 2
check "skips comments and blank lines" bash -c "! grep -q 'comment' <<<\"\$0\"" "$out"

echo "kpi-board board.py"
B="$KIT/template/.claude/skills/kpi-board/board.py"
cp "$ROOT/board/board.json" "$T/board.json"
check "repo board.json is valid" python3 "$B" "$T/board.json"
check "writes BOARD.md" test -s "$T/BOARD.md"
echo '[{"kind":"kpi","name":"X","score":120,"target":90,"note":"n"}]' > "$T/badboard.json"
refute "rejects a score over 100" python3 "$B" "$T/badboard.json"
echo '[{"kind":"kpi","name":"X","score":50,"target":90}]' > "$T/nonote.json"
refute "rejects a KPI with no evidence note" python3 "$B" "$T/nonote.json"

echo "boards.py (local boards, no Claude calls)"
BP="$KIT/boards/boards.py"; export BOARDS_HOME="$T/boards"; PAGE="$T/boards/index.html"
mkdir -p "$T/proj/sub" "$T/other"
printf 'import json\nprint(json.dumps({"<b>k</b>":[{"<b>col</b>":"<b>x</b>"}],"t":"<b>y</b>"}))\n' > "$T/proj/status.py"
check "add registers a project" python3 "$BP" add "Demo <b>n</b>" "$T/proj" --status "python3 status.py"
refute "add refuses a missing folder" python3 "$BP" add "Nope" "$T/nope"
refute "add refuses a clashing name" python3 "$BP" add "demo b n b" "$T/other"
check "log finds the project from a subfolder" bash -c "cd '$T/proj/sub' && python3 '$BP' log 'Shipped <b>it</b>'"
refute "log outside any project is refused" bash -c "cd '$T' && python3 '$BP' log 'nowhere'"
check "refresh runs" python3 "$BP" refresh
check "page shows the project, its data and its log" bash -c "grep -q 'Demo' '$PAGE' && grep -q 'b&gt;x' '$PAGE' && grep -q 'b&gt;it' '$PAGE'"
check "boards folder and page are private" python3 -c "import os,sys; sys.exit(any(os.stat(p).st_mode & 0o077 for p in ('$T/boards','$PAGE','$T/boards/projects.json')))"
echo 'raise SystemExit("<b>boom</b>")' > "$T/proj/status.py"; python3 "$BP" refresh >/dev/null 2>&1
check "a failing status command is shown, with the last good result" bash -c "grep -q 'boom' '$PAGE' && grep -q 'b&gt;x' '$PAGE'"
refute "nothing in the page is unescaped" grep -qE '<b>(x|y|k|n|col|it|boom)</b>' "$PAGE"
python3 "$BP" add "Good" "$T/other" --status "echo still-here" >/dev/null 2>&1
for bad in 'import sys; sys.stdout.buffer.write(b"\xff\xfe ok-bytes")' 'print(chr(34)+chr(92)+"ud800"+chr(34))'; do
  echo "$bad" > "$T/proj/status.py"; rm -f "$PAGE"; python3 "$BP" refresh >/dev/null 2>&1
  check "odd output doesn't stop the page: ${bad:0:22}" grep -q still-here "$PAGE"
done
printf '{"at":"x","kind":"y","what":"\\ud800"}\n[1]\nnot json\n' >> "$T/boards/logs/good.jsonl"; rm -f "$PAGE"; python3 "$BP" refresh >/dev/null 2>&1
check "odd log lines don't stop the page" grep -q still-here "$PAGE"
echo '{"what": "x", "bad": ' > "$T/boards/status/good.json"; rm -f "$PAGE"; python3 "$BP" refresh >/dev/null 2>&1
check "a damaged status file doesn't stop the page" grep -q still-here "$PAGE"
check "no temporary files are left behind" test -z "$(find "$T/boards" -name '*.tmp')"
python3 "$BP" add "Slow" "$T/proj/sub" --status "sleep 4 & sleep 4; echo x" >/dev/null 2>&1
python3 "$BP" refresh >/dev/null 2>&1 & sleep 1
s0=$(date +%s); python3 "$BP" log "while refreshing" --project Good >/dev/null 2>&1
check "log doesn't wait for a status command" test $(( $(date +%s) - s0 )) -lt 2
wait
BOARDS_TIMEOUT=1 python3 "$BP" refresh >/dev/null 2>&1
check "a slow status command is stopped and reported" grep -q 'longer than 1 second' "$PAGE"
refute "and its child processes are stopped too" pgrep -f "sleep 4"
check "the deepest project wins" bash -c "cd '$T/proj/sub' && python3 '$BP' log deep | grep -q Slow"
check "remove works" bash -c "python3 '$BP' remove Slow && ! python3 '$BP' list | grep -q Slow"
git init -q "$T/repo"; git -C "$T/repo" -c user.name=t -c user.email=t@t commit -q --allow-empty -m x; git -C "$T/repo" worktree add -q "$T/repo-wt" 2>/dev/null
python3 "$BP" add "Repo" "$T/repo" >/dev/null 2>&1
check "log works from a sibling git worktree" bash -c "cd '$T/repo-wt' && python3 '$BP' log hi | grep -q Repo"
cp "$T/boards/projects.json" "$T/pj"; echo '[{' > "$T/boards/projects.json"
refute "a typo in projects.json stops add" python3 "$BP" add "X" "$T/other"
check "and leaves the file alone" grep -qx '\[{' "$T/boards/projects.json"; cp "$T/pj" "$T/boards/projects.json"
mkdir -p "$T/gone/.claude/board"; echo '[{"kind":"old-board"}]' > "$T/gone/.claude/board/board.json"
python3 "$BP" add "Gone" "$T/gone" >/dev/null 2>&1; python3 "$BP" refresh >/dev/null 2>&1; echo '[{' > "$T/gone/.claude/board/board.json"; python3 "$BP" refresh >/dev/null 2>&1
check "a damaged board.json is reported, and the old board kept" bash -c "grep -q 'old-board' '$PAGE' && grep -q 'board.json' '$PAGE'"
python3 "$BP" add "Gone" "$T/gone" --status "echo moved-project" >/dev/null 2>&1; python3 "$BP" refresh >/dev/null 2>&1; rm -rf "$T/gone"; python3 "$BP" refresh >/dev/null 2>&1
check "a missing folder keeps the last good result" grep -q "moved-project" "$PAGE"
git init -q "$T/wtb"; git -C "$T/wtb" -c user.name=t -c user.email=t@t commit -q --allow-empty -m x; git -C "$T/wtb" worktree add -q "$T/wtb-wt" 2>/dev/null
refute "log isn't fooled by an inherited GIT_DIR" bash -c "cd '$T/wtb-wt' && GIT_DIR='$T/repo/.git' python3 '$BP' log wrong"
# shellcheck disable=SC2016  # $GIT_DIR is expanded by the status command, on purpose
python3 "$BP" add "Env" "$T/other" --status 'echo "gitdir=[$GIT_DIR]"' >/dev/null 2>&1; GIT_DIR=/nowhere python3 "$BP" refresh >/dev/null 2>&1
check "status commands don't inherit GIT_DIR" grep -qF 'gitdir=[]' "$PAGE"
check "schedule runs a copy in the boards folder, with absolute paths" bash -c "cd '$T' && BOARDS_HOME=boards python3 '$BP' schedule --dry-run | python3 -c '
import plistlib, sys
d = plistlib.loads(sys.stdin.buffer.read())
sys.exit(not (d[\"StartInterval\"] == 1800 and d[\"ProgramArguments\"][1].endswith(\"/boards/boards.py\") and d[\"ProgramArguments\"][1].startswith(\"/\") and \"starter-kit\" not in d[\"ProgramArguments\"][1] and d[\"EnvironmentVariables\"][\"BOARDS_HOME\"].startswith(\"/\")))'"
unset BOARDS_HOME

echo "package-skills.sh (claude.ai ZIPs)"
check "packages spec and kpi-board" "$KIT/package-skills.sh" "$T/zips"
check "ZIP has the skill folder at its root" bash -c "unzip -Z1 '$T/zips/kpi-board.zip' | grep -qx 'kpi-board/SKILL.md'"
refute "rejects an unknown skill" "$KIT/package-skills.sh" "$T/zips" no-such-skill
for z in spec kpi-board; do
  check "packaged $z uses only Agent Skills spec frontmatter keys" bash -c "unzip -p '$T/zips/$z.zip' '$z/SKILL.md' | python3 -c '
import sys, yaml
meta = yaml.safe_load(sys.stdin.read().split(\"---\")[1])
sys.exit(0 if set(meta) <= {\"name\", \"description\", \"license\", \"compatibility\", \"metadata\", \"allowed-tools\"} else 1)'"
done

echo "Docs: source tags, relative links, skill frontmatter"
check "check_docs.py" python3 "$ROOT/tests/check_docs.py"

echo "eval fixture starts broken (so the eval measures a real fix)"
mkdir -p "$T/fx"; cp -R "$ROOT/eval/fixture/." "$T/fx/"
refute "fixture check.sh fails before any fix" "$T/fx/check.sh"

echo
echo "$pass passed, $fail failed"
[[ $fail -eq 0 ]]
