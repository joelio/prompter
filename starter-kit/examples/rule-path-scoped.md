---
paths:
  - "src/api/**/*.ts"
---
<!-- Example .claude/rules/api.md: loads only when Claude works on matching files. Rename and edit. -->
- Validate request bodies with the zod schemas in src/api/schemas/; don't hand-roll checks.
- Every new endpoint needs an entry in openapi.yaml, because CI fails without it.
