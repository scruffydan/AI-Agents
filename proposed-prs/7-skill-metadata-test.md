Test skill metadata and links against the portable format

Nothing checked skill frontmatter against the limits the harnesses
apply, and the reference-file test listed two skills by hand, so
thorough-plan's link to feature-record.md was never checked.

One test now checks every skill: frontmatter holds only name and
description, the name matches its directory and the specification's
pattern and length, the description fits 1,024 characters without angle
brackets, SKILL.md stays within 500 lines, and every relative Markdown
link resolves.

Co-Authored-By: Claude Fable 5.2 <noreply@anthropic.com>
