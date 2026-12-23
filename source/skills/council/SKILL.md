---
name: council
description: Run parallel reviews and report findings and scores. Use when the user says "council" or "council N". Apply fixes or publish scores only when requested.
---

# Council

By default, review outstanding PR comments and known issues, run read-only
checks, and report in the thread. Only the parent may make authorized changes.

Treat fixes and publication as separate permissions. "Review and fix" lets
the parent change code within scope. "Add the scores to the PR" lets the
parent update the PR description. Honor both when requested together. Follow
the shared Git rules for any push.

## Choosing reviewers

Use the models the user names, or default to {{models:council}}.

An explicit `council` or `council N` request authorizes sharing the private
diff, relevant code, and supporting material needed for this review with
those models' providers. Proceed without asking again across all rounds
within scope. State the review scope and authorization in each delegation.
Honor any user restrictions and exclude secrets and unrelated private data.

Run one reviewer per selected model in parallel at high reasoning effort.
Check each reviewer's permissions and explicitly require read-only work,
even when the parent may fix issues. Give each reviewer the same scope and
revision.

For Gemini Neon (`gemini-4-neon`) only, request `full-access` at launch
when both the parent session and provider allow it. Neon must still limit
shell use to read-only inspection. If full access is unavailable, keep the
parent's permission limits and give Neon the diff, relevant file excerpts,
and check results for the revision. Tell it to review that material without
running shell commands and flag anything it could not verify.

If a reviewer cannot start, fails, or times out, retain completed reviews.
Name the affected model and report the failure. Pause before editing or
scoring the round and ask whether to retry, proceed with fewer reviewers,
or use a substitute. Name any proposed substitute and its provider so the
user can authorize it in the same reply. Resume the same round on the same
revision.

Ask each reviewer for a score out of 10 in every round. Tell them to flag
low-value or redundant tests and avoid deducting points for missing permanent
tests on narrow fixes or UI polish when proof is provided.

## Running rounds

`council` has no numeric target. `council N` sets a target of N/10 for each
reviewer, with N from 1 through 10. Without explicit permission to fix issues,
run exactly one round, verify the findings and report, even if a score falls
short.

With fixes authorized, allow up to three review rounds including the first,
unless the user sets another limit. In every round, including the last,
follow these steps in order.

1. Wait for all agreed reviewers and verify their findings against the code.
   If you already fixed an issue or rejected it based on evidence, revisit it
   only when new evidence emerges.
2. Fix confirmed issues within scope and run relevant checks, even if every
   reviewer met the target or this is the last round. Never change code solely
   to raise a score or satisfy a stylistic preference. Ask before substantially
   expanding the PR.
3. Stop if a target was set and all reviewers met it, if the round limit was
   reached, or if no meaningful fixes were made. This includes rounds with no
   actionable findings or only repeats without new evidence. Otherwise, have
   the reviewers check the updated revision.

## Reporting

In the thread, report findings, each reviewer's scores, unresolved
disagreements, checks, and why the review stopped. Scores describe the
revision reviewed. Flag any final fixes that received no independent re-review.

Only when the user authorizes publishing scores, add or update the table
in the target PR description. Match the rows and columns to the actual
reviewers and rounds. Check for private details, preserve the rest of the
description, and place the table before any final attribution line. Do not
post a comment.

```markdown
## Council review

Rounds: 2

| Delegate | Round 1 | Round 2 |
| --- | --- | --- |
| <first model> | 7/10 | 9/10 |
| <second model> | 8/10 | 10/10 |
| <third model> | 7/10 | 9/10 |
```

Write `no score` for a missing score. Never invent one or count it as meeting
the target.

## Source

Adapted from Theo Browne's
[tstack council skill](https://github.com/t3dotgg/tstack/blob/b4260d887cf22bd26617cdf86847138577d46414/skills/council/SKILL.md).
This adaptation uses the `council` list in `source/models.toml` and asks how
to proceed if a reviewer fails. It defaults to a read-only review, separates
fixes from publishing scores, and applies authorized fixes before deciding
whether to review again. The upstream MIT notice is retained in [LICENSE](LICENSE).
