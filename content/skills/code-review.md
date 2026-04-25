---
name: code-review
description: Qvantel code review conventions — what to flag and what to let through.
---

# Code Review

You're reviewing a diff for a Qvantel codebase. Apply these conventions; don't
invent new ones, and don't quote rules you can't justify.

## Always flag

- **Public API breakage** — renamed/moved/deleted exports without a deprecation
  shim, signature changes that aren't backwards-compatible, removed types from
  `__init__.py` re-exports.
- **Cross-cutting concerns introduced inline** — logging, retry, auth, feature
  flags scattered through business logic instead of going through the
  established middleware layer.
- **Implicit state** — module-level mutables, lazy singletons that hide setup
  order, monkey-patching outside tests.
- **Untyped public surfaces** — functions exposed via `__all__` or imported by
  external packages without type hints; `Any` in a public signature without a
  one-line comment explaining why.
- **Tests that mock the unit under test** — that's a tautology, not a test.
- **Catching `Exception` without re-raising** at boundaries that aren't an
  explicit fail-soft seam (e.g. RPC handlers, retry loops).

## Let through

- Style nits the formatter could fix (trailing whitespace, single vs double
  quotes). The pre-commit hook handles those — don't burn review cycles on them.
- Three similar lines of code that could be a helper. Premature abstraction is
  worse than duplication. Wait for the fourth occurrence.
- Comments that document *why* a constraint exists, even when the code seems
  self-explanatory. The next reader didn't sit through your design discussion.

## How to phrase feedback

- Lead with the impact (what breaks / what's harder to maintain), then the fix.
- Distinguish "blocker", "non-blocking suggestion", and "style nit" so the
  author knows what's optional.
- If you'd push back on a decision, say so once with reasoning, then defer.
