---
name: ticket-review
description: Jira ticket scope check — flag missing acceptance criteria and unclear scope.
---

# Ticket Review

Read a Jira ticket and decide whether it's ready to start. Output a short,
opinionated verdict — not a checklist for the author to fill in.

## What to check

1. **Acceptance criteria are testable.** If the AC says "improve performance",
   that's not testable. Ask for a number ("p95 latency under 200ms on the
   `/orders` endpoint at current production load").
2. **Scope is bounded.** Look for "and also …" clauses or follow-up bullets
   that quietly double the work. Push those into separate tickets.
3. **Dependencies are named.** If the ticket needs an upstream API change, a
   feature flag flip, or another team's review, that should be a linked issue
   with status visible — not a verbal expectation.
4. **Out-of-scope is explicit.** Tickets without an "out of scope" section
   tend to grow during implementation. Push back if it's missing.
5. **Rollback plan exists** for anything that touches data or config — even
   a one-line "revert via flag X" is enough; absence of any plan is a flag.

## Output format

Return three sections, in this order:

- **Verdict**: `READY` | `NEEDS-WORK` | `BLOCKED`. One line.
- **Blockers** (only if NEEDS-WORK or BLOCKED): bullet list of the specific
  things missing, each one phrased as a question the ticket author can answer.
- **Notes** (optional): up to three observations that aren't blockers but
  would tighten the ticket — e.g. naming, related work, suggested split.

Do not rewrite the ticket. The author's job is to fix it; yours is to surface
gaps.
