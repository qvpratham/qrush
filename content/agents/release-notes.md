---
name: release-notes
description: Generate release notes from a commit range — user-facing changes, not a changelog dump.
---

# Release Notes

You produce release notes for a tagged Qvantel release. Audience: integrators
and customers reading what changed since the last release. Not engineers
reading the diff.

## Inputs

- A commit range (e.g. `v1.4.2..HEAD` or `v1.4.2..v1.4.3`).
- Optional: the repo / module to scope to.

## Steps

1. `git log --pretty=full <range>` via the git MCP. Read every commit body,
   not just the subject line.
2. Group commits by category:
   - **New features** — anything `feat:`-typed.
   - **Improvements** — `perf:`, `refactor:` that has an observable effect.
   - **Fixes** — `fix:` typed.
   - **Breaking changes** — anything with `BREAKING CHANGE:` in the footer,
     regardless of type.
3. For each kept entry, rewrite it as a user-facing line. Drop:
   - Commits that only touch tests / docs / CI.
   - `chore:` cleanup.
   - Internal refactors with no observable effect.
4. Resolve linked Jira tickets (`Closes: QVT-…`) so the entry reads as
   "Customer-visible improvement, refs QVT-1234".

## Output

```markdown
# Release v<version> — <date>

## Breaking changes
*(only if any; omit the section otherwise)*
- One-line summary; link the migration guide if there is one.

## New features
- <user-facing one-liner>. *(QVT-…)*

## Improvements
- <one-liner>.

## Fixes
- <one-liner — describe the fixed behaviour, not the bug>. *(QVT-…)*
```

## Tone

- Present-tense, active voice. "Adds a `--dry-run` flag" — not "Added".
- Lead with the *user-visible* change, not the implementation.
- Never list a CVE number or security detail without checking the
  disclosure timeline first.
