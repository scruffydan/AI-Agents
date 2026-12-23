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

Get approval for each closure, comment, cleanup action, and thread archive.
Never merge or close a teammate's PR. Use
`leaving-pr-comments` for every GitHub comment.

## 1. Check if the work is still needed

Use read-only operations to check GitHub and the current default branch
unless the user requests a local-only assessment. Report any evidence gaps.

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
   - **Settle:** if supported, propose settling or archiving the thread separately.

   Ask which actions to take unless the user already specified them. Approval
   for one action grants no permission for the others.
2. **Act:** Carry out only the approved actions. Before posting an approved
   closure notice, verify on GitHub that our PR was closed in favor of the
   other PR. If you cannot verify that, skip the notice and explain why.
   Use only recorded handles for cleanup (task ID, PID after checking its
   command line, database or branch name). Never select by port, process name,
   or pattern. Leave shared data, unidentified resources and uncommitted
   user work untouched and note them.
3. **Report and settle:** Summarize what succeeded, what you skipped, and any
   blockers. Leave the thread open if any approved action failed or was skipped.
   Settle or archive it as the final action only if the user explicitly approved
   that step and any PRs still open are ones the user agreed to leave open.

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
DROP requires approval for each action, including archival, and verifies
closures before announcing them. Harness-specific tool names were replaced
with portable wording. CONTINUE defaults to read-only assessment and uses
`modernize` for explicitly authorized PR updates.
The description was rewritten to say what the skill does, and this source note
was added. The upstream MIT notice is retained in [LICENSE](LICENSE).
