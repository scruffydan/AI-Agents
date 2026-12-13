---
name: brainstorming
description: Explore unresolved requirements or design alternatives before implementation. Use when the approach is still open, or when the user explicitly asks for the brainstorming agent; not for routine text edits or fully specified small changes.
---

# Explore a Design Before Implementation

Work in the current conversation by default. Use the configured-agent path below
only when the user explicitly requests the brainstorming model or agent.

Understand the current code and the user's intended outcome. Reuse requirements,
constraints, and decisions already established in the conversation. Match the
amount of design work to the project's stakes and the change's complexity.

Ask focused questions only when missing information materially affects the design.
Continue independent investigation while waiting. For meaningful alternatives,
explain their trade-offs and recommend the simplest adequate approach.

Present the proposed behavior, affected components, data flow, and relevant error
handling and verification. Keep the explanation proportional to the change;
validate unresolved decisions without requiring approval after every section.
Honor authorization already given for implementation.

Record substantial agreed decisions in a design document when useful to the task
or required by the repository. Do not create documents, branches, or commits just
because brainstorming occurred. Reuse the agreed design during implementation.
When recording a consequential choice, include its context, status, rationale,
and consequences. Keep proposals distinct from accepted decisions, and link any
superseding decision rather than erasing the earlier rationale.

## Configured Brainstorming Agent

In Codex, Claude Code, and Antigravity, delegate to the `brainstorm` agent.
Antigravity inherits the session model. If a specific model was requested,
verify it is active before delegating. Pass the user's request,
relevant conversation context, constraints, and established decisions so it can
work independently. Return its ideas to the user and incorporate follow-up feedback.

In OpenCode, use the `brainstorm` primary agent and confirm its active model in
`/models`. Selecting an agent by ID leaves the session model unchanged; desktop
agent switching can restore that agent's remembered or configured model. Loading
this skill alone does not select a model.

Keep this path read-only in both the current conversation and the agent: do not
edit files. Use read-only inspection within the active harness's tools and
permissions. In OpenCode, obtain approval before running shell commands. Delegated
agents must follow their configured tools and instructions. If the requested agent
or model is unavailable, report the limitation instead of silently substituting
another model.

## Source

Started as an adaptation of Jesse Vincent's
[superpowers brainstorming skill](https://github.com/obra/superpowers/blob/612fbcdd01be93b7e3432f04fc8a864e2c3b8a88/skills/brainstorming/SKILL.md)
and has since been rewritten. It keeps the purpose of exploring a design before
implementation, without upstream's mandatory use, one-question-at-a-time
dialogue, or sectioned design presentation. The configured-agent path is local.
The upstream MIT notice is retained in [LICENSE](LICENSE).
