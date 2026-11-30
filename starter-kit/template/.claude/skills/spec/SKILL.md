---
name: spec
description: Interview the user to turn a rough idea into a written, testable spec (SPEC.md) before any code is written.
disable-model-invocation: true
argument-hint: "[rough idea]"
---

The user wants to build: $ARGUMENTS
(If that line still reads as a placeholder, as it does in claude.ai chat, take the idea from the user's message.)

Interview me until you could write the spec.

- First, read the relevant code so you don't ask anything the repo already answers. With no repo to read (in claude.ai chat, say), ask about the existing system instead.
- Ask a few questions at a time, multiple-choice where you can, and only about parts that aren't pinned down. Cover scope and what's out of scope, behaviour at the edges, error handling, data and interfaces, constraints (performance, security, compatibility), and how we'll know it's done.
- Keep going until the answers add up.

Then write `SPEC.md` (or the path I give you) with these sections. In claude.ai chat, make it a document I can download and add to my project:
1. **Goal**: one paragraph
2. **Non-goals**
3. **Requirements**: numbered, each one testable
4. **Edge cases**
5. **Interfaces / data**
6. **Verification**: the exact commands or checks that prove each requirement is met
7. **Open questions**

Don't write implementation code. When the spec is done, tell me to start a fresh session (`/clear` in Claude Code, a new chat in claude.ai) with: `implement SPEC.md. verify each requirement and show the evidence`. Later, the `reviewer` agent can check the result against SPEC.md.
