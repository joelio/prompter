<!--
  CLAUDE.md: loaded into EVERY session, so every line costs attention on every task.
  Rules for this file (from code.claude.com/docs/en/best-practices and /memory):
    - Only write what Claude can't find by reading the repo, or would waste time rediscovering.
    - Stay under ~200 lines. Use concrete, checkable wording ("run X", not "test properly").
    - Don't describe the file layout or architecture Claude can read for itself; record DECISIONS and GOTCHAS.
    - "Must always / must never" rules belong in hooks or permission deny rules, not here.
    - Procedures belong in .claude/skills/. Rules for certain files belong in .claude/rules/ with paths:.
    - Personal preferences go in CLAUDE.local.md (gitignored).
  HTML comments like this one are stripped before Claude sees the file, so they cost nothing.
  Delete any section you don't need. Run /context all to confirm it loaded.
  For a finished example (9 lines, tested in prompter's eval), see prompter's starter-kit/examples/CLAUDE.example.md.
-->

# Commands
<!-- Exact commands. The test/check commands matter most: they let Claude check its own work. -->
- Install: `TODO`
- Run app locally: `TODO`
- Test (all): `TODO`
- Test (single file): `TODO`
- Typecheck: `TODO`
- Lint/format: `TODO`

# Verification
<!-- How to prove a change works beyond unit tests: run the real thing. -->
- Before saying a task is done, run the relevant tests and show the command and its output.
- UI changes: TODO (e.g. "start the dev server and check the page in the browser")

# Conventions
<!-- Only the ones Claude would get wrong by copying what it sees. Say why. -->
- TODO (e.g. "Use the error helpers in src/lib/errors.ts; never throw raw strings, because logging depends on the error type")

# Gotchas
<!-- Misleading code, env vars tests need, directories that look dead but aren't. -->
- TODO (e.g. "Integration tests need DATABASE_URL set, see .env.example")

# Decisions
<!-- Things decided in meetings or people's heads, which the code doesn't show. -->
- TODO (e.g. "Deploys go through CI only; never deploy from a laptop")

<!-- Lessons: when Claude makes the same mistake twice, add the fix here (or run /lesson). -->
