---
name: council
description: Run three parallel reviews and report the findings and scores. Use when the user says "council" or "council N". Apply fixes or publish scores only when requested.
---

# Council

By default, the parent and all delegates are read-only. Review outstanding
PR comments and known issues, run read-only checks, and report in the thread.
A target score sets a goal without granting permission to make changes.

Treat fixes and publication as separate permissions. "Review and fix" lets
the parent change code within scope. "Add the scores to the PR" lets the
parent update the PR description. Honor both when requested together.

Run three read-only delegates in parallel at high reasoning effort, one on each
of these models: {{models:council}}. Use the models the user names instead, if
any. If a model cannot be started from this harness, say which one and ask
before running a smaller council or substituting another model.

Ask each delegate for a score out of 10 in every round. Tell them to flag
low-value or redundant tests and avoid deducting points for missing permanent
tests on narrow fixes or UI polish when proof is provided.

## Running rounds

`council` defaults to one round with no numeric target. `council N` sets a
target of N/10 for each reviewer, with N from 1 through 10. Without explicit
permission to fix issues, run exactly one round and report, even if a score
falls short.

With fixes authorized, allow up to three rounds including the initial review.
Use a different limit only if the user explicitly requests it. In each round,
wait for all reviewers and verify their findings against the code before
editing. Stop if any of the following applies.

- Every reviewer meets the requested target, if one was set.
- No actionable findings remain.
- The only findings repeat issues already addressed or rejected with evidence,
  and the reviewers provide no new evidence.
- The round limit has been reached.

Otherwise, fix confirmed issues within scope and run relevant checks. Start
another round only after meaningful fixes. Never change code solely to raise
a score or satisfy a stylistic preference. If the changes would substantially
expand the PR, stop and check with the user.

## Reporting

In the thread, report findings, each reviewer's scores, unresolved
disagreements, and why the review stopped.

Only when the user authorizes publishing scores, add or update the table
in the target PR description. Preserve the rest of the description and place
the table before any final attribution line. Do not post a comment.

```markdown
## Council review

Rounds: 2

| Delegate | Round 1 | Round 2 |
| --- | --- | --- |
| <first model> | 7/10 | 9/10 |
| <second model> | 8/10 | 10/10 |
| <third model> | 7/10 | 9/10 |
```

Write `no score` if a delegate omits one; never invent a score.

## Source

Adapted from Theo Browne's
[tstack council skill](https://github.com/t3dotgg/tstack/blob/b4260d887cf22bd26617cdf86847138577d46414/skills/council/SKILL.md).
The delegate paragraph now takes its default models from the `council` list in
`source/models.toml`, filled in at build time, and asks before running without
one of them. This adaptation defaults to a read-only review and requires
separate authorization for fixes and publishing scores. The upstream MIT
notice is retained in [LICENSE](LICENSE).
