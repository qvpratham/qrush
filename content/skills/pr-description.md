---
name: pr-description
description: Qvantel PR description template — context, change, validation, rollback.
---

# PR Description

Write the PR body in this exact four-section structure. Skip a section only if
it genuinely doesn't apply (rare).

## Context

Why this change is happening. One paragraph. Link the Jira ticket as
`[QVT-1234](url)`. If the change is driven by a customer or compliance ask,
say so — that affects how reviewers prioritise it. Don't restate what the
ticket already says; summarise the *decision* the team made and the
constraints that shaped it.

## Change

What's actually different in the diff. Bullet list, one bullet per surface.
Reviewers should be able to map each bullet to a hunk in the diff.

- New public APIs / config flags (with default values).
- Renamed or deprecated symbols.
- Touched migrations / schema changes (call out backfill cost).
- Anything subtle that wouldn't be obvious from `git diff`.

## Validation

How you know this works. Mix of:

- Unit / integration tests added — name the cases, not the file count.
- Manual testing performed (commands run, screenshots if UI).
- Production-like environment hits (staging, smoke-test).

If a piece is *not* covered (e.g. "no test for the rollback path because we
verified manually"), say so explicitly — reviewers shouldn't have to guess
the gaps.

## Rollback

Exactly what to do if this breaks in production. The bar: someone on-call at
3am should be able to follow this without context. Examples:

- "Revert this commit; no schema changes."
- "Toggle feature flag `xyz` to off; new behaviour falls back to legacy path."
- "Run migration `0042_revert.sql`; no data loss because the column is
  additive."

If rollback isn't trivial, this is a sign the change should be split.
