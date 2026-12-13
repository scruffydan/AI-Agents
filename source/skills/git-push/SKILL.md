---
name: git-push
description: Check the outgoing commits, branch, remote, and readiness to publish, then push. Use before a git push.
---

# Git Push

Find the destination repository's default branch and apply your push
authorization rules to every destination ref, even from a topic branch. Leave
unrelated working-tree changes alone.

Before pushing:

- Follow the push or PR guidance in `verification-before-completion`. For message
  conventions, consult `git-commit` without rewriting existing commits.
- Identify the source commit and exact destination refs. For each ref, inspect
  the outgoing commits and diff for unintended files and sensitive data.
  Use an available local secret scanner if appropriate, without printing secrets.
- Confirm the intended changes are committed and assess divergence. Handle
  rejection or divergence under the shared Git rules and repository policy.

For a single-branch push, name the verified remote and one explicit refspec.
For example, from the checked topic branch use
`git push --no-follow-tags origin HEAD:refs/heads/my-topic`. A bare `git push`
can select additional refs or a different remote through configuration. If
multiple refs are in scope, specify each verified refspec explicitly.

When a force push is explicitly authorized, use
`--force-with-lease=<destination-ref>:<expected-sha>` with the observed remote
SHA for that ref.

Report the push result. Check applicable CI or PR status within the requested
scope and use the environment's monitoring tools when waiting is requested.
A successful push alone does not establish that tests or deployment succeeded.
