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

For code reviews or `council N`, ask each delegate for a score out of 10. Tell
them to flag low-value or redundant tests and not deduct points for missing
permanent tests on narrow fixes or UI polish when proof is provided.

## Running rounds

- Verify findings against the code as they arrive. Wait for all delegates to
  finish before making any changes. Without permission to fix, report after
  one round, even if a score falls short.
- When fixes are authorized, fix confirmed issues within scope, run relevant
  checks, and have the delegates review the changes. Stop when all delegates
  reach the requested score or no actionable findings remain. Report any
  shortfall.
- Fight scope creep: never add tests or helpers just to chase nits or higher
  scores. If the PR size starts to grow meaningfully from review changes, stop
  immediately and check with the user.

## Reporting

Report all results in the thread. Only when the user authorizes publishing
scores, add or update the table in the target PR description. Preserve the
rest of the description and place the table before any final attribution
line. Do not post a comment.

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
