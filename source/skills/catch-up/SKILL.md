---
name: catch-up
description: Bring the user up to speed on an old thread, PR, or branch, assess whether the work is still needed, and recommend next steps. Use when the user says "catch up" or "catch me up".
---

# Catch Up

Get the user back into flow on an old thread with minimal cognitive load, or
recommend clearing it out if the work is no longer needed.

A "catch up" request is read-only by default. Assess the work and recommend
next steps. Rebase only when the user explicitly requests a branch update.
Push only when explicitly authorized, and follow the shared Git rules.
Keep local-only requests local.

Closing PRs or issues, posting comments, and stopping processes require
separate approval. Never merge or close a teammate's PR. Use
`leaving-pr-comments` for every GitHub comment.

## 1. Check if the work is still needed

Check live GitHub and the current default branch using read-only operations.
Report any evidence gaps.

- Was our PR already merged or closed?
- Does the problem still exist on the default branch (not fixed, removed, or
  obsoleted by newer architecture)?
- Is a core teammate already further along (merged fix or further-along open
  PR)?
- Is it still significant enough to deserve the user's attention?

Choose **DROP** only when the evidence is clear. Choose **CONTINUE** when the
work is still needed or when dropping is a borderline call.

## 2A. DROP — recommend, then act on approval

1. **Recommend:** Lead with DROP and the evidence. List each action you propose,
   with links:
   - **Close:** this thread's open PR(s) and obsolete issues we opened, each with
     a one-line reason. If closing in favor of a teammate's *open* PR, leave the
     shared bug/feature issue open for their PR to close.
   - **Notify:** if closing in favor of a teammate's open PR, a comment on their
     PR saying ours (link it) was closed in favor of theirs and asking them to
     let the user know directly if theirs won't merge.
   - **Clean up:** task-started processes and resources (dev servers, watchers,
     tunnels, preview processes, temp databases/branches, PR watches) and the
     recorded handle for each.

   Stop there and ask which actions to take. Do not close, comment, or clean up
   before the user approves.
2. **Act:** Carry out only the approved actions. Stop processes and resources
   strictly by recorded handle (task ID, PID after checking its command line,
   DB/branch name), never by port, process name, or pattern. Leave shared data,
   unhandled items, and user-owned dirty worktree files untouched and note them.
3. **Settle:** If every approved close and comment succeeded, settle or archive
   the thread as your last action when the harness supports it, then post a
   brief receipt. On any failure, report the blocker and leave the thread
   unsettled.

## 2B. CONTINUE — assess and ELI5

1. **Assess:** Determine whether the branch needs a rebase, a rewrite, or
   no changes. Recommend the smallest appropriate next step.
   - Leave the branch untouched unless the user explicitly authorized an update.
   - For an authorized PR update, follow `modernize` within that authorization.
     Skip its push step unless the user authorized pushing.
   - For an authorized local rebase without a PR, preserve uncommitted edits
     and use a clean worktree.
2. **ELI5:** Leave the thread unsettled and summarize in plain English so the
   user can scan it in 15 seconds (no commit logs or diff play-by-play):
   - **What this is:** one sentence on the problem and why it still matters.
   - **Where it's at:** PR/issue link, what's built, rebase/rework status, and
     live CI/review state.
   - **What's left:** 1–3 bullets on actual blockers or remaining work.
   - **Next step:** one concrete action or single decision, recommendation
     first.

## Source

Adapted from Theo Browne's
[tstack catch-up skill](https://github.com/t3dotgg/tstack/blob/b4260d887cf22bd26617cdf86847138577d46414/skills/catch-up/SKILL.md).
DROP now recommends closes, comments, and cleanup and waits for approval
instead of acting automatically. Harness-specific tool names were replaced
with portable wording. CONTINUE defaults to read-only assessment and uses
`modernize` for explicitly authorized PR updates.
The description was rewritten to say what the skill does, and this source note
was added. The upstream MIT notice is retained in [LICENSE](LICENSE).
