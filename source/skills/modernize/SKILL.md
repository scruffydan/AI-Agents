---
name: modernize
description: Rebase a pull request onto its current base, or assess whether an aging PR is still worth landing. Use for explicit PR rebases and requests to refresh or modernize an old PR.
---

# Modernize

Choose the route from the user's request before taking any action.

- **Assessment only** ("Is this PR still worth landing?"). Inspect available
  evidence read-only, recommend a disposition and stop. Do not fetch into local
  refs, create a checkout, rebase, push, or change the PR. Report evidence gaps.
- **Rebase** requests go from PR preparation to **Rebase without losing intent**.
- **Modernize** requests require reassessment first. Proceed only if the recommendation is
  `MODERNIZE` and the user authorized updating the branch.

## Guardrails

- Treat existing worktree changes as user-owned. Rebase in an isolated checkout
  and leave the active worktree intact.
- An explicit request to rebase or modernize a PR targets only its head branch
  in its head repository. Respect local-only requests and the shared push rules.
  Confirm before rewriting another contributor's branch. Never update the base,
  retarget, merge, close, or expand scope as part of this workflow.
- Do not post a PR comment unless the user asked for one. Use the
  `leaving-pr-comments` skill for every comment posted on the user's behalf.

## Prepare the PR

Resolve the PR and record its URL, state, base, head repository and branch,
current head SHA, author, checks, and review state. Inspect the PR diff to
identify the behavior the rebase must preserve. For authorized updates, fetch
the exact head and base from their respective repositories without pulling into
local branches. If the head changed, reassess it before proceeding. Record the
fetched head SHA for the push lease.

## Reassess an aging PR

Read the title, body, linked issues, commits, review threads, and complete diff.
State the original goal. Find the merge base and inspect commits and diffs added
to the base branch since the PR diverged. Search merged and open PRs when titles,
code paths, or behavior suggest a replacement or competing implementation.

Look beyond overlapping lines:

- Has the same user-facing problem already been solved?
- Did APIs, types, schemas, dependencies, or architectural boundaries change?
- Do both sides now claim ownership of the same behavior or invariant?
- Was the code being changed deleted, moved, or intentionally simplified?
- Would landing the PR restore an old behavior or create two ways to do the
  same thing?
- Is the original benefit still large enough to justify the maintenance cost?

Do not describe a PR as current merely because Git reports no conflicts.

### Choose a disposition

Use one of these recommendations:

- **MODERNIZE**: the goal is still useful and the implementation remains the
  right shape. Recommend rebasing and testing it.
- **REWORK**: the goal is still useful, but a mechanical rebase would preserve
  the wrong implementation. Explain the smallest credible rewrite and stop
  unless the user also asked for that rework.
- **CLOSE**: the PR is superseded, obsolete, directionally wrong, or no longer
  worth its cost. Cite concrete evidence and stop. Do not spend time rebasing an
  obsolete branch, and do not close it without explicit permission.

Be willing to recommend `CLOSE`. Age alone is not evidence, and sunk effort is
not a reason to keep a PR alive.

## Rebase without losing intent

Only follow these steps for an authorized update. A recommendation alone
grants no permission to change a branch.

1. Create an isolated checkout at the recorded PR head.
2. Rebase its commits onto the freshly fetched base branch.
3. Resolve each conflict according to the PR's current intent and the base
   branch's newer invariants. If a conflict reveals a product or architecture
   disagreement, ask the user for the decision needed to continue a plain rebase.
   When modernizing, reconsider the disposition.
4. Compare the pre-rebase and post-rebase commit series with `git range-diff`
   and inspect the final diff. Confirm that no intentional behavior disappeared
   and no already-landed behavior was reintroduced.
5. Run the repository's focused checks for the touched area. Distinguish real
   failures from pre-existing or infrastructure failures.
6. For an authorized push, follow `git-push` to target only the PR's head branch,
   with an explicit lease tied to the recorded SHA. If the lease fails, fetch
   and reassess rather than overwriting new work.

## Report

For a plain rebase, report the PR URL, rebase and push result, checks, and any
unresolved conflicts. For assessment or modernization, lead with `MODERNIZE`,
`REWORK`, or `CLOSE` and the reason. Include the relevant details below.

- meaningful changes on the base branch;
- conceptual conflicts or confirmation that none were found;
- the rebase and push result, if performed;
- checks run and their results;
- the remaining decision or work, with a link to the PR.

Separate observed facts from judgment. Say what could not be verified instead
of manufacturing confidence.

## Source

Adapted from Theo Browne's
[tstack modernize skill](https://github.com/t3dotgg/tstack/blob/6efae364201abc9d9f07443e9caa461f42e51090/skills/modernize/SKILL.md).
This adaptation distinguishes a requested rebase from reassessing an aging PR
and scopes branch updates to the PR's recorded remote head. The upstream MIT
notice is retained in [LICENSE](LICENSE).
