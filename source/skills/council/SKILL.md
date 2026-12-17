---
name: council
description: Review work with three read-only reviewers from different model providers, fixing real findings in rounds until each reaches a target score. Use when the user says "council" or "council N".
---

# Council

Before auditing, address outstanding PR comments, fix known issues, and run
checks (skip fixes to code being replaced).

Run three read-only delegates in parallel at high reasoning effort, one on each
of these models: {{models:council}}. Use the models the user names instead, if
any. If a model cannot be started from this harness, say which one and ask
before running a smaller council or substituting another model.

For code reviews or `council N`, ask each delegate for a score out of 10. Tell
them to flag low-value or redundant tests and not deduct points for missing
permanent tests on narrow fixes or UI polish when proof is provided.

## Running rounds

- Verify each delegate's findings against the code as results arrive, but do
  not edit files until all delegates finish the round.
- Fix real bugs and run fresh rounds until every delegate hits `N/10` (or is
  satisfied).
- Fight scope creep: never add tests or helpers just to chase nits or higher
  scores. If the PR size starts to grow meaningfully from review changes, stop
  immediately and check with the user.

## Reporting

Report all results in the thread. If a PR is open, edit the PR description (do
not post a comment) to place this table before the final attribution line:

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
one of them. The report table names those models instead of upstream's
examples. The description was rewritten to say what the skill does, and this
source note was added. The upstream MIT notice is retained in
[LICENSE](LICENSE).
