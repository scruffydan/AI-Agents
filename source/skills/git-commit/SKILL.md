---
name: git-commit
description: Drafts commit messages that match repository conventions and creates authorized commits. Use when committing or drafting a commit message.
---

# Git Commit

The parent owns staging and committing under the shared Git rules. For message
drafting or convention checks alone, identify the intended changes and leave
the index and history untouched.

For a commit, follow `verification-before-completion` and use `update-readme`
when applicable. Inspect `git diff --cached` after staging the intended changes.
Resolve conflicting scope without silently including or unstaging unrelated work.

## Route message drafting

Prefer the configured `git-commit` drafting agent when available and delegation
is permitted. Use its configured model profile.

Give the child the repository location, intended scope, and any conventions
already established in the session. Let it inspect the history needed to establish
conventions. Request the proposed message, reviewed files, a brief summary of
changes and conventions, and concerns, without raw Git logs.

If delegation is unavailable or prohibited, report that limitation and draft
locally. Reuse reliable conventions already in context, or inspect the minimum
history needed to establish them.

When the parent drafts, apply the same rules the drafting agent follows: match
the repository's instructions and existing format (conventional, free-form, or
custom), including prefixes, scopes, capitalization, subject length, body style,
and issue references. Describe the actual change and its purpose, and do not
invent issue references or claims.

## Validate and commit

Match the message to the final staged diff, revising it if the scope changed.
After committing, report the hash and verification results. Use `git-push` for pushes.
