---
name: commit-message
description: Conventional commits with Qvantel scope conventions.
---

# Commit Message

Write a single commit message. One concern per commit; if you can't fit the
*why* into one paragraph, the commit should be split.

## Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

- **type**: `feat`, `fix`, `chore`, `refactor`, `docs`, `test`, `perf`, `build`.
  Use `feat:` only for a wholly new capability the user can observe.
- **scope** (optional but encouraged): the package or module touched, in
  lower-case-hyphenated form (`api`, `billing-pipeline`, `infra-deploy`).
  Skip the scope only when the change is genuinely repo-wide.
- **subject**: imperative, no trailing period, ≤72 chars. "Add", "Fix",
  "Rename" — not "Adds", "Added".

## Body

Explain *why*, not what — the diff already says what. One paragraph minimum
when the change isn't obvious. Examples worth writing about:

- Non-obvious tradeoffs ("chose locking over retry because the conflict
  window is microseconds in practice").
- External constraints driving the change ("billing team needs this column
  before their migration on 2026-05-01").
- Alternatives considered and rejected, briefly.

Skip the body only when the subject genuinely tells the whole story.

## Footer

Ticket linkage and breaking-change call-outs:

- `Refs: QVT-1234` — single ticket reference.
- `Closes: QVT-1234, QVT-1235` — when the commit fully resolves the ticket(s).
- `BREAKING CHANGE: <description>` — required when the public surface
  shifts.

Do not add `Co-Authored-By` lines unless someone else genuinely co-authored
the change.
