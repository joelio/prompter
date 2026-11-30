---
name: lesson
description: "Turn a correction into a lasting fix in CLAUDE.md, a path rule, a skill, a hook or a deny rule. Use after a correction, or when the user says \"remember this\" or \"don't do that again\"."
argument-hint: "[what went wrong, optional]"
---

Something went wrong in this session that shouldn't happen again. $ARGUMENTS

1. **State the lesson** in one sentence: what Claude did, what it should do instead, and why.
2. **Choose where it goes** (pick exactly one):
   | If the lesson is… | Put it in |
   |---|---|
   | A fact every session needs (command, convention, gotcha, decision) | `CLAUDE.md` in the right section |
   | Only relevant to certain files or directories | `.claude/rules/<topic>.md` with a `paths:` frontmatter glob |
   | A multi-step procedure | A skill: `.claude/skills/<name>/SKILL.md` (new or existing) |
   | An absolute "must always / must never" with no exceptions | A hook or `permissions.deny` entry in `.claude/settings.json` |
   | Personal to me, not the team | `CLAUDE.local.md` or `~/.claude/CLAUDE.md` |
   | Something Claude could find by reading the code | Nowhere. Say so and stop. |
3. **Check for duplicates and conflicts** with what's already in those files. Update an existing line rather than adding a near-copy.
4. **Write it concretely**: a checkable instruction plus the reason. No CAPITALS for emphasis. Keep CLAUDE.md under 200 lines; if it's getting long, propose moving something out.
5. **Apply it:**
   - For CLAUDE.md, rules and skills, make the edit and show me the diff.
   - For hooks and permission rules, show the exact JSON and ask before writing it, because it changes what's enforced for everyone.
