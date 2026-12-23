# AI harness configs

Personal agents, skills, and instructions for Codex, Claude Code, OpenCode, and
Antigravity.
Edit shared source files, then build and install them for the harnesses you use.

Requires Python 3.11+ and OpenCode V2 for OpenCode output.
There are no third-party Python dependencies.

## Install

Run the picker, or name the harnesses to install:

```bash
./install.py                 # Interactive harness, local-context, and repository setup
./install.py codex claude    # Install selected harnesses
./install.py --all           # Install all four
./install.py codex --init-local  # Also create an optional machine-local context template
```

With no arguments, the installer asks which harnesses to install, whether to
create `local.md` (default: no), and which repository URL or path to clone (blank:
skip). Explicit harness names or options do not trigger these extra setup prompts.

Choose one form; `--all` cannot be combined with harness names. Explicit names
or `--all` also work unattended. Add `--work` for work models or `--force` to
replace changed files without confirmation. To use a specific Python interpreter,
run `/path/to/python3.11 install.py` with the same arguments.

The installer skips unchanged entries, asks before replacing changed entries,
and saves replacements under `~/.ai-agents-backups/<timestamp>-<suffix>/`. Unrelated
entries are left alone.

Retired agents and skills listed in [install.py](install.py) are moved to the
same backup folder, with the same confirmation, unless the build still produces
them. Removing any other entry from this repository does not remove its
installed copy.

| Harness | Base instructions | Agents | Skills |
|---|---|---|---|
| Codex | `~/.codex/AGENTS.md` | `~/.codex/agents/` | `~/.agents/skills/` |
| Claude Code | `~/.claude/CLAUDE.md` | `~/.claude/agents/` | `~/.claude/skills/` |
| OpenCode | `~/.config/opencode/AGENTS.md` | `~/.config/opencode/agents/` | `~/.config/opencode/skills/` |
| Antigravity | `~/.gemini/config/AGENTS.md` | `~/.gemini/config/agents/` | `~/.gemini/config/skills/` |

Antigravity also reads `~/.gemini/GEMINI.md`, which Gemini CLI uses as its
global context. The installer writes `~/.gemini/config/AGENTS.md` instead so
these instructions stay out of Gemini CLI. If you keep rules in both files,
Antigravity loads both, and its global rules share a 20,000-token budget.

Google documents `~/.gemini/config/AGENTS.md` for the Antigravity App and CLI.
Loading this file in the standalone IDE and IDE extensions is unverified. See
[Antigravity rules by surface](https://antigravity.google/docs/rules/#configuration-by-surface).

`THIRD_PARTY_NOTICES.md` is installed beside each harness's base instructions:
`~/.codex/THIRD_PARTY_NOTICES.md`, `~/.claude/THIRD_PARTY_NOTICES.md`,
`~/.config/opencode/THIRD_PARTY_NOTICES.md`, and
`~/.gemini/config/THIRD_PARTY_NOTICES.md`. It carries the full notices for
adapted agents and shared prompts without adding license text to model prompts.
Skill licenses remain beside their `SKILL.md` files.

The installer moves these retired entries to its backup folder:

- Agents `code-readability`, `code-redundancy`, and `code-simplifier`, replaced
  by `code-maintainability`.
- Agents `explore` and `sidebar`, and the `implementation-workflow` skill.
- The `mode-thorough-plan` skill and OpenCode's
  `~/.config/opencode/agents/thorough-plan.md` agent, replaced by the
  `thorough-plan` skill.

The repository no longer generates custom commands; older installed commands
are left alone.

### OpenCode settings

`install.py` leaves `opencode.json` alone. To install the repository's settings
(requires Bash):

```bash
./opencode-init.sh
```

This replaces the entire config, including provider settings. For an existing
setup, review the replacement or merge [source/opencode.json](source/opencode.json)
manually. The initializer asks before replacing a changed file, backs it up with
private permissions, and installs the config with mode `600`. `--yes` skips
confirmation and still backs up; unchanged files are skipped, and destination
symlinks are refused.

Older configs must remove any global `read "*"` allowance to restore native
`.env` prompts. Later agent-specific rules can still override those prompts.

### Antigravity CLI settings

`install.py` leaves `~/.gemini/antigravity-cli/settings.json` alone. If
`~/.gitconfig` includes or symlinks files outside the workspace (for example,
under `~/dotfiles/`), Antigravity's terminal sandbox blocks `git` from reading
them. To add read-only `read_file(...)` allow rules for those files without
overwriting your other CLI settings:

```bash
./antigravity-init.py
```

The initializer detects external files referenced by your global Git config
(includes, symlinks, XDG `~/.config/git/` files, `core.excludesfile`, and
`core.attributesfile`) and merges them into `permissions.allow`. For conditional
includes, run the script from each relevant repository using its absolute path.
Git evaluates conditions in the current directory. Repository-local settings
do not grant file access. A failed Git query stops setup before any changes.

Like OpenCode, the initializer asks before changing an existing file. Use
`-y` or `--yes` for unattended updates. Both paths save the previous file under
`~/.ai-agents-backups/antigravity-<timestamp>-<suffix>/settings.json` before
merging the new rules. The initializer refuses symlinks and keeps settings and
backups private (mode `600`). Fresh installs and unchanged rules need no prompt
or backup. If the rules are already present, only file permissions are corrected.

This applies to the standalone Antigravity CLI (`agy`). It does not configure
the Antigravity desktop app or hosts that launch `agy acp` with an isolated
`--gemini-dir` (such as T3 Code). Inside a Git worktree whose `.git` file points
outside the workspace, standalone `agy --sandbox` also needs the parent
repository's `.git` directory allowed in `permissions.allow`.

## Build without installing

```bash
./build.py                              # All harnesses
./build.py codex claude                  # Selected harnesses
./build.py --work                        # Work model mappings
./build.py opencode --opencode-provider opencode
```

Each build replaces `build/` with output for the selected harnesses. Each
`build/<harness>/` includes an unchanged copy of root `THIRD_PARTY_NOTICES.md`
beside its base instructions. Keep this file with redistributed configurations.
`--opencode-provider` accepts `openai` or `opencode` and cannot be combined with
`--work`, whose OpenCode models use Google Vertex. Configure Vertex credentials,
project, location, and model access separately on the work machine.

## Customize

| What to change | Where to edit |
|---|---|
| Agent instructions and model profile | `source/agents/<name>.md` |
| Shared skills and supporting files | `source/skills/<name>/` |
| Base instructions for all harnesses | [source/prompts/AGENTS.md](source/prompts/AGENTS.md) |
| Shared instruction fragments | `source/prompts/` |
| Models, including work mappings | [source/models.toml](source/models.toml) |
| Harness formats, tools, effort, and permissions | [renderers.py](renderers.py) |

Rebuild and reinstall after editing. `build/` is generated.

### Add an agent

```bash
./new.py agent database-review \
  --description "Review database queries and identify performance problems."
```

Edit `source/agents/database-review.md`. Put `description` and `model_profile`
in the TOML frontmatter and instructions below it. Use `--profile` to override
the default `deep_review` profile. Agents target all supported harnesses by
default. Repeat `--harness` to restrict the agent to a subset. Only restricted
agents need a `harnesses` field.
New shared agents use each renderer's defaults without Python changes. Claude
Code gives them read-only file tools, and Antigravity gives them `read_file`
and `run_command`; an agent that needs other access, such as the web, needs a
named exception in `renderers.py`. `new.py` prints this reminder when either
harness is selected.

### Add a skill

```bash
./new.py skill database-debugging \
  --description "Investigate slow database queries and explain their causes."
```

Edit `source/skills/database-debugging/SKILL.md`. Use a YAML header delimited by
`---` lines. Write `name` and `description` once each on separate lines. The name
must match the folder. Use a nonempty description of up to 1,024 characters
without angle brackets. For plain text, start with a letter. Quote ambiguous
values such as `"on"` or `"Review: check the diff"` using JSON double quotes or
YAML single quotes. Include a nonempty instruction body and keep it portable
across harnesses. Link supporting files with relative paths inside the skill
folder. When copying a skill folder, the build expands `{{models:<name>}}` in
Markdown files using lists from `source/models.toml`. See
[Models and harness settings](#models-and-harness-settings).

Builds and installs exclude macOS `.DS_Store`, Windows `Thumbs.db`, `ehthumbs.db`
and `Desktop.ini`, and the `.claude` folders Claude Code leaves beside files it
edits. Windows metadata names match regardless of capitalization. Content
comparisons ignore these entries so they do not trigger unnecessary reinstalls.

Both creation commands require lowercase names with single hyphens, refuse to
overwrite existing content, and create TODO instructions to finish before
installing. `--description` is optional.

### Credit adapted material

When an agent, prompt, or skill adapts upstream material, link the upstream
source pinned to a commit and keep its license notice in this repository,
outside the text sent to the model:

- Skills: copy the upstream `LICENSE` file unchanged beside `SKILL.md`, and add
  the skill to the table in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
- Agents and shared prompts: these are single files, so put the upstream link,
  copyright line, and license text in `THIRD_PARTY_NOTICES.md`. Keep license text
  out of the file itself; an agent may carry a short attribution that points
  there.

To see which adapted upstream files changed after their pins, run:

```bash
GH_TOKEN="$(gh auth token)" ./upstream.py   # token optional; raises the API limit
./upstream.py --list                        # offline: pinned files and where they are cited
```

The script reads pins from the links above, compares each file's content at the
pin with the upstream default branch, and lists the upstream commits and a review
command for each change. It never edits pins: decide whether to adopt the change,
then update every link to the same commit. Exit status is 0 when nothing changed,
1 when a file changed or disappeared upstream, and 2 when a link is broken or one
file has different pins.

### Models and harness settings

Agent model profiles refer to entries in `source/models.toml`. Each profile has
`codex`, `claude`, and `opencode` model IDs for its targets, plus an
`antigravity` model tier. Optional `*_work` values apply with `--work`,
falling back to the normal value when omitted. OpenCode model IDs include
their reasoning variant, such as `#high`.

Antigravity limits model choice. Its subagent `model` field documents only the
tiers `inherit`, `flash`, and `pro`, not model IDs, and the docs do not say
which models `flash` and `pro` run. Every profile therefore uses `inherit`, so
Antigravity agents run the session's model; agents cannot use different
models there. Pick the model in the app's Orchestrator settings, with
`agy --model`, or with `/model` in the CLI; `agy models` lists the available
names. See the [models](https://antigravity.google/docs/models) and
[subagents](https://antigravity.google/docs/subagents) docs.

Skills can name models through a list in `source/models.toml`. The build
replaces `{{models:<name>}}` in skill Markdown with the `models` list from
`[<name>]`. With `--work`, it uses `models_work` when present. Use letters,
digits, underscores or hyphens in the list name, with no spaces in the
placeholder. Malformed placeholders and unknown lists fail the build before
it replaces the previous output.

For example, `{{models:council}}` selects the reviewers in `[council]`. Edit
that list and reinstall to change the default lineup. Council requests one
read-only reviewer per model.

Explicitly requesting `council` or `council N` authorizes the providers of
the selected models (your named models or the installed defaults) to receive
the private diff, relevant code, and supporting material needed for all rounds
of that review. Council excludes secrets and unrelated private data. The
harness may still require approval. If a reviewer fails, Council keeps
completed reviews and asks how to proceed before using a substitute.

Council requests full access for Gemini Neon so it can inspect the repository
without repeated shell prompts. In T3 Code, this requires a Full Access parent
session. In that mode, Neon's read-only role relies on instructions. When
full access is unavailable, Council supplies the diff, relevant excerpts, and
check results for Neon to review without shell commands.

For native settings, edit `render_codex`, `render_claude`, `render_opencode`, or
`render_antigravity` in `renderers.py`. Each function keeps its defaults and named exceptions together.
A new primary mode needs a renderer case and a shared agent definition.

Agent instructions can include shared fragments from `source/prompts/`:

```text
{{include:_report-only-intro.md}}
```

## Use skills and modes

Browse [source/skills](source/skills) for the available workflows, including
brainstorming, planning, code review, debugging, Git tasks, and pull requests.

The `code-maintainability` agent and shared coding instructions adapt selected
practices from the [Ponytail skill](https://github.com/DietrichGebert/ponytail/blob/df9e89941d50419fd5bcf1de41e28097f1db49b2/skills/ponytail/SKILL.md):
inspect affected code, prefer compatible reuse, and preserve safeguards. Its MIT
notice is in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). The agent
reports recommendations; the parent handles implementation and verification.

A full review runs four specialists: `code-correctness`, `code-security`,
`code-performance`, and `code-maintainability`. `code-correctness` looks for
defects from a context that did not write the change; the parent keeps
integration and the final judgment.

The optional `code-blast-radius` reviewer traces indirect effects on consumers,
interfaces, configuration, dependencies, timing, and persisted or wire data.
Ask `code-review` for a targeted blast-radius pass, especially for API/schema
changes, shared libraries, or migrations. It is not part of the four-specialist
full review. This agent only inspects and reports: it separates
confirmed risks, investigated and cleared cases, and unresolved assumptions,
then recommends checks or remedies for the parent to execute.

It adapts selected ideas from Cursor's
[pstack blast-radius skill](https://github.com/cursor/plugins/blob/df581122cde17e6e27686b5a448bde23e4ad4318/pstack/skills/blast-radius/SKILL.md);
the upstream MIT notice is in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
The agent uses the same model profile and harness defaults as `code-maintainability`;
the permission limits below still apply.

Commit implementation changes as you go in logical units. Keep local
commits lightweight and use focused checks during implementation when warranted,
with broader relevant validation at PR readiness.
Reuse valid local or CI results instead of repeating checks for each commit or
push. Inspection can be sufficient for small documentation or other low-impact edits.

| Harness | Example |
|---|---|
| Codex | `$code-review` |
| Claude Code | `/code-review` |
| OpenCode | Load `@code-review` |
| Antigravity | Ask for `code-review` by name |

Use the `thorough-plan` skill for detailed read-only planning in any harness.
OpenCode also provides a `brainstorm` primary agent. After
selecting `brainstorm`, confirm the active model in `/models`: selecting a primary
agent by ID can leave the session model unchanged.

### Project context

For substantial work that needs continuity, the `project-context` skill reuses
existing issues, PRs, or project records. When a local handoff file is needed, use
one rolling `CONTEXT.md` at the project root or an existing equivalent. Keep active
goals, important decisions, status, verification, and next actions concise.

Update the record at meaningful handoffs. At completion, cancellation, or
supersession, preserve lasting information in existing issues, PRs, or documentation
before pruning obsolete progress. Retain unrelated active work and unresolved
risks. When nothing remains active, leave `No active work` and useful pointers.
Avoid documents per feature or session and separate context archives.

We adapt selected practices from [GitHub Spec Kit](https://github.com/github/spec-kit):
observable acceptance criteria, linked tasks, and verification evidence. The
optional [detailed feature outline](source/skills/thorough-plan/feature-record.md)
is for complex work; small changes can stay in chat. Read-only planning presents
proposed records in the response; saving or cleaning them requires writing
authorization. Spec Kit is not a dependency; see the
[design rationale and sources](docs/feature-context.md).

### Machine-local context

Shared base instructions consult `~/.config/ai-agents/local.md` when it exists
and is readable. If it is absent or inaccessible, agents continue normally without
a missing-configuration notice. Work machines can omit it or use it for approved
work context; no personal wiki is assumed.

To create an optional neutral template while installing:

```bash
./install.py codex --init-local
```

The new file is created with mode `600`. Existing files, directories, and symlinks
are preserved, even with `--force`. Normal installation leaves this file alone.
Without a cloned wiki, the template contains a heading and plain Markdown setup
guidance, with no active knowledge pointer. To also clone a repository, use your
existing Git SSH/HTTPS authentication:

```bash
./install.py codex --init-local --clone-repo git@github.com:OWNER/REPOSITORY.git
```

`--clone-repo` accepts a Git URL, SSH repository address, or local repository path.
It clones into `~/Knowledge/<repo-name>/`, stripping a trailing `.git`.
Local paths such as `.` and `/path/to/wiki/.` use the resolved directory name.
Build validation completes before cloning, so invalid build options leave no clone.
It refuses an existing destination, including a symlink, even with `--force`,
and leaves `local.md` untouched in that case. Once the installer reserves a
new destination, a failed clone still initializes
`local.md` when `--init-local` is selected, pointing to the requested repository's
`AGENTS.md` at its intended checkout location. Agents report an unavailable checkout
or entry point and continue without it. The installer stops harness installation
and returns an error; inspect any remaining clone destination before retrying.
It does not move an existing checkout. Git is required only when this option is used.

Existing checkouts under `~/.config/ai-agents/<repo-name>/` are not moved or
deleted. To relocate one, move the complete checkout, including `.git` and any
uncommitted work, to `~/Knowledge/<repo-name>/` when no session is using it.
Then update its pointer in `~/.config/ai-agents/local.md` and any saved
project/workspace paths or filesystem permissions. The installer preserves
existing local context, so rerunning `--init-local` will not rewrite an old pointer.

If an earlier setup keeps its knowledge pointer in `~/.config/ai-agents/shared-knowledge.md`,
copy the approved pointer into `local.md` before reinstalling. The installer does
not migrate that file, and the new shared instructions consult only `local.md`.

The flags are independent: cloning alone does not create `local.md`. Combining
both flags creates a pointer to `~/Knowledge/<repo-name>/AGENTS.md` in a **new**
`local.md` after reserving the new destination, even if Git fails or the entry
point is not yet present. With no repository specified, `--init-local` creates the
neutral template. Always use `AGENTS.md` as a knowledge repository's entry point.
Existing local context is preserved. Use this example when updating a machine's
knowledge pointer or adding the post-merge wiki reminder:

```markdown
# Machine-local context

## Shared knowledge

For shared knowledge, read `~/Knowledge/<repo-name>/AGENTS.md`.
Use its selective retrieval and pending-correction guidance.
Keep capture and curation writes in the dedicated knowledge project.
Report unavailable or stale configured knowledge.
Do not broaden sandbox access for retrieval.
This file grants no synchronization or publishing permission.

When a change lands on a project's default branch, check whether it makes an
existing wiki summary materially out of date. If it does, follow the wiki's
authorized inbox workflow and link to the landed revision.
```

Replace `<repo-name>` with the actual checkout directory name; it is not a literal
folder name. `--init-local` alone does not clone a repository.
Keep private locations and content out of public repos. Configure each host
separately and test fresh-session retrieval with its actual permissions. Wiki access and synchronization require separate configuration.

## Permission limits

Report-only instructions apply to the agents; enforcement differs by harness:

- OpenCode agents deny file edits and ask before shell commands. Subagents also
  deny questions and further delegation. The `git-commit` agent allows only the
  exact Git commands listed in its renderer without approval; other forms,
  flags, and redirects require approval.
- Claude reviewers have read/search tools, and `docs-fetcher` has web tools.
  `git-commit` also has Bash, which its frontmatter cannot restrict by command.
- Antigravity agents have `read_file` and `run_command`, because in `agy`
  1.5.17 only the shell can list or search files. Their frontmatter cannot
  restrict commands, so as on Codex, report-only behavior relies on their
  instructions and Antigravity's command sandbox. That sandbox is set per
  project or globally, not per agent, and it blocks files outside the
  workspace, including a Git config that `~/.gitconfig` includes from
  elsewhere. Plain `git` then fails, and agents may retry with
  `GIT_CONFIG_GLOBAL=/dev/null`, ignoring your global settings. `git` could
  still read `~/.gitconfig` itself in testing, so keeping the settings there
  avoids this. `commandExecutionPolicy` only controls approval prompts.
  `docs-fetcher` has only `search_web`, so its answers come from search results
  rather than fetched pages. `agy` 1.5.17 silently drops retired tool names
  (`grep_search`, `list_dir`, `find_by_name`, `read_url_content`), although
  older changelogs say custom agents keep them.
- Codex agents inherit the parent's sandbox and approval policy. Their config
  files do not establish a narrower permission boundary; report-only behavior
  also relies on their instructions.

OpenCode's global config asks before access outside the project and preserves
native read and shell defaults. Native reads ask for `.env` and `.env.*`, with
`.env.example` allowed. Permissions are ordered: any agent-specific `read "*"`
allowance must be followed by sensitive-file `ask` rules and then the example-file
allowance. See the [V2 permissions documentation](https://opencode.ai/v2/docs/permissions/).

## Checks

```bash
python3 -m unittest discover -s tests
```

Tests use temporary repositories and isolated home directories. Build checks cover
agent metadata, model references, includes, TOML, duplicate agent paths, and
each skill's entry point, metadata, body and direct local file links before
replacing output. Skill validation covers this repository's single-line format.
Harness-specific YAML loading and live permissions remain unverified by these
tests. The OpenCode permission tests model the rules locally.
