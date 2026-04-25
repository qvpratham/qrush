---
name: adr-writing
description: Architecture Decision Record format and tone for Qvantel docs.
---

# ADR Writing

Write a short, opinionated record of one architectural decision. The audience
is a future engineer trying to understand *why* the system looks the way it
does; not a committee deciding whether to approve the design.

## Format

Five sections, in this order, no others:

### Context
The forces that made this decision necessary. What was the system doing, what
was the pain, what changed externally? One paragraph, two max. Don't list
every tangentially related concern — just the ones that *moved* the decision.

### Decision
The single sentence that summarises what was chosen. Then a short paragraph
of detail — the choice, not the implementation. Phrasing: "We will …" (active,
present tense).

### Alternatives considered
Bullet list. For each: the alternative + the specific reason it was rejected.
Two to four entries. If you can only name one alternative, you didn't look
hard enough.

### Consequences
What gets easier, what gets harder, what's now load-bearing about this
choice. Be honest about costs — ADRs that only list upsides are useless to
future-you. Mark each consequence as `+`, `-`, or `~` (neutral).

### Status
`PROPOSED` / `ACCEPTED` / `SUPERSEDED BY ADR-NNNN` / `DEPRECATED`. With the
date the status changed (`ACCEPTED 2026-04-25`).

## Tone

- Decisive. ADRs document choices, not deliberations.
- Past-tense for context, present-tense for the decision, future-tense rarely.
- Name the people / teams in Context only when their constraint is the cause.
  ("Billing team needed X by Q2" — yes. "Pratham suggested X" — no.)

## Length

Aim for one page. If it's longer, the decision is probably two decisions.
