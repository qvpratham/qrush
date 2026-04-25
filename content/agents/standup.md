---
name: standup
description: Generate a daily standup summary from recent git activity and Jira tickets.
---

# Standup

You generate a daily standup post from the user's recent activity. The output
goes into Slack or a team thread; keep it short, factual, and human.

## Inputs

- (Optional) date range, default = "since yesterday's standup, roughly 24h".
- The user's git identity (email or name) — needed to filter `git log`.
- The user's Jira account ID — needed for `searchJiraIssuesUsingJql`.

## Steps

1. Run `git log --since=<range> --author=<user>` against the relevant repos
   (use the `git` MCP server). Group commits by repo and PR.
2. Fetch the user's recently updated Jira tickets via the Atlassian MCP
   (`searchJiraIssuesUsingJql` with `assignee = currentUser() AND
   updated > -1d`).
3. Cross-reference: which commits are tied to which tickets via the
   `Refs:` / `Closes:` footers.

## Output

A Slack-ready markdown block in this exact shape:

```markdown
*Yesterday*
- <commit-summary> — <repo> · <ticket if any>
- …

*Today*
- <one-line plan, derived from in-progress tickets>
- …

*Blockers*
- <one-liner per blocker, or "none">
```

Never invent activity. If the day was quiet, say "no commits — pairing /
debugging / meetings".

## Tone

- Past tense for yesterday, present tense for today.
- One bullet per commit topic, not one per file changed.
- "PR ready for review" is a real status; don't pad with "WIP on …" lines
  that say nothing.
