#!/bin/bash
# Offline tests for the starter kit. No Claude calls, no network. Run: tests/run.sh
set -uo pipefail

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
BP="$KIT/boards/boards.py"; export BOARDS_HOME="$T/boards"
mkdir -p "$T/proj/sub"; echo one > "$T/proj/data.txt"
# The status command counts its own runs, so the tests can see when it was skipped.
printf 'import json,pathlib\np=pathlib.Path("runs"); n=int(p.read_text()) if p.exists() else 0; p.write_text(str(n+1))\nprint(json.dumps({"kpis":[{"name":"<b>x</b>","value":n+1}]}))\n' > "$T/proj/status.py"
check "add registers a project" python3 "$BP" add "Demo" "$T/proj" --status "python3 status.py" --watch data.txt
check "boards folder is private" python3 -c "import os,sys; sys.exit(os.stat('$T/boards').st_mode & 0o077)"
check "log finds the project from a subfolder" bash -c "cd '$T/proj/sub' && python3 '$BP' log 'Shipped <i>it</i>'"
refute "log outside any project is refused" bash -c "cd '$T' && python3 '$BP' log 'nowhere'"
check "refresh runs" python3 "$BP" refresh
check "page shows the project" grep -q "Demo" "$T/boards/index.html"
refute "page escapes HTML from data and logs" grep -qE '<b>x</b>|<i>it</i>' "$T/boards/index.html"
python3 "$BP" refresh >/dev/null 2>&1
check "unchanged project is skipped" test "$(cat "$T/proj/runs")" -eq 1
echo two-two > "$T/proj/data.txt"; python3 "$BP" refresh >/dev/null 2>&1
check "changed project is refreshed" test "$(cat "$T/proj/runs")" -eq 2
echo 'raise SystemExit("boom")' > "$T/proj/status.py"; python3 "$BP" refresh --force >/dev/null 2>&1
check "a failing status command is shown" grep -q "boom" "$T/boards/index.html"
check "and the last good status is kept" grep -q "&lt;b&gt;x&lt;/b&gt;" "$T/boards/index.html"
check "schedule --dry-run prints a valid plist" bash -c "python3 '$BP' schedule --dry-run | python3 -c 'import plistlib,sys; assert plistlib.loads(sys.stdin.buffer.read())[\"StartInterval\"] == 1800'"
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
