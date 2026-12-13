---
name: update-readme
description: Check whether the README and project instructions need updates after changes to behavior, setup, commands, or configuration. Use before committing such changes; skip internal-only refactors.
---

# Keep Project Guidance Current

When behavior, setup, or structure changes, check the README and any repository
or directory-specific agent instructions that apply to the changed files.
Update only the affected commands, requirements, configuration, public behavior,
or architecture guidance.
Create new documentation when users or maintainers need guidance that existing
documents cannot accommodate clearly.

Keep examples consistent with the actual implementation and repository commands.
Review the rendered text or Markdown structure for broken links, stale references,
and confusing wording. Documentation-only edits do not need tests that restate
prose.

Complete this check before committing or handing off user-facing changes.
