"""Build checks; every write stays in a temporary repository copy."""

from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest


REPO = Path(__file__).resolve().parents[1]


class BuildTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        shutil.copytree(REPO / "source", self.root / "source")
        for name in ("build.py", "renderers.py", "THIRD_PARTY_NOTICES.md"):
            shutil.copy2(REPO / name, self.root / name)

    def build(self, *args):
        result = subprocess.run(
            [sys.executable, "build.py", *args], cwd=self.root, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_notices_ship_with_each_harness_outside_prompt_text(self):
        self.build()
        notices = (self.root / "THIRD_PARTY_NOTICES.md").read_bytes()
        for harness, base, agent in (
            ("codex", "AGENTS.md", ".codex/agents/code-blast-radius.toml"),
            ("claude", "CLAUDE.md", "agents/code-blast-radius.md"),
            ("opencode", "AGENTS.md", "agents/code-blast-radius.md"),
            ("antigravity", "AGENTS.md", "agents/code-blast-radius.md"),
        ):
            with self.subTest(harness=harness):
                output = self.root / "build" / harness
                self.assertEqual((output / "THIRD_PARTY_NOTICES.md").read_bytes(), notices)
                agent_text = (output / agent).read_text()
                self.assertIn("THIRD_PARTY_NOTICES.md", agent_text)
                for text in (agent_text, (output / base).read_text()):
                    self.assertNotIn("Permission is hereby granted", text)

    def test_missing_notices_does_not_replace_previous_build(self):
        self.build()
        output = self.root / "build"
        original = {path.relative_to(output): path.read_bytes()
                    for path in output.rglob("*") if path.is_file()}
        (self.root / "THIRD_PARTY_NOTICES.md").unlink()

        result = subprocess.run(
            [sys.executable, "build.py"], cwd=self.root, capture_output=True, text=True,
        )

        self.assertNotEqual(result.returncode, 0)
        self.assertIn("THIRD_PARTY_NOTICES.md", result.stderr)
        self.assertEqual(
            {path.relative_to(output): path.read_bytes()
             for path in output.rglob("*") if path.is_file()},
            original,
        )

    def test_codex_agent_text_survives_toml_rendering(self):
        body = 'Match \\bword\\b in C:\\queries, keep the literal """ delimiter.'
        source = self.root / "source/agents/code-security.md"
        _, metadata, _ = source.read_text().split("+++", 2)
        source.write_text(f"+++{metadata}+++\n\n{body}")

        self.build("codex")

        rendered = self.root / "build/codex/.codex/agents/code-security.toml"
        instructions = tomllib.loads(rendered.read_text())["developer_instructions"]
        self.assertEqual(instructions.strip(), body)

    def test_codex_brainstorm_text_survives_toml_rendering(self):
        body = 'Match \\bword\\b in C:\\queries, keep the literal """ delimiter.'
        source = self.root / "source/agents/brainstorm.md"
        _, metadata, _ = source.read_text().split("+++", 2)
        source.write_text(f"+++{metadata}+++\n\n{body}")

        self.build("codex")

        rendered = self.root / "build/codex/.codex/agents/brainstorm.toml"
        instructions = tomllib.loads(rendered.read_text())["developer_instructions"]
        self.assertEqual(instructions.strip(), body)

    def test_default_build_renders_all_harnesses_with_bare_codex_models(self):
        self.build()

        for harness in ("opencode", "claude", "codex"):
            self.assertTrue((self.root / "build" / harness).is_dir())
        for agent in (self.root / "build/codex/.codex/agents").glob("*.toml"):
            with self.subTest(agent=agent.name):
                self.assertNotIn("/", tomllib.loads(agent.read_text())["model"])

    def test_build_excludes_os_metadata_and_preserves_hidden_resources(self):
        skills = self.root / "source/skills"
        names = (".DS_Store", "Thumbs.db", "ehthumbs.db", "Desktop.ini", "THUMBS.DB", "desktop.ini")
        for directory in (skills, skills / "code-review", skills / "code-review/examples"):
            directory.mkdir(parents=True, exist_ok=True)
            for name in names:
                (directory / name).write_bytes(b"OS metadata")
        for name in (".example", ".directory"):
            (skills / "code-review" / name).write_text("keep this resource")
        for directory in (skills, skills / "code-review"):
            (directory / ".claude/.cc-writes").mkdir(parents=True, exist_ok=True)

        self.build()

        for name in (*names, ".claude"):
            self.assertEqual(list((self.root / "build").rglob(name)), [])
        for directory in ("codex/.agents/skills", "claude/skills", "opencode/skills"):
            for name in (".example", ".directory"):
                self.assertEqual(
                    (self.root / "build" / directory / "code-review" / name).read_text(),
                    "keep this resource",
                )

    def test_code_review_skill_names_only_existing_agents(self):
        skill = (self.root / "source/skills/code-review/SKILL.md").read_text()
        named = set(re.findall(r"`(code-[a-z-]+)`", skill))
        self.assertIn("code-correctness", named)
        for name in sorted(named):
            with self.subTest(agent=name):
                self.assertTrue((self.root / f"source/agents/{name}.md").is_file())

    def test_retired_explore_agent_is_not_built(self):
        for args in ((), ("--work",)):
            with self.subTest(args=args):
                self.build(*args)
                for target in ("claude/agents/explore.md", "opencode/agents/explore.md",
                               "codex/.codex/agents/explore.toml"):
                    self.assertFalse((self.root / "build" / target).exists(), target)

    def test_shared_base_instructions_propagate_to_all_harnesses(self):
        body = (self.root / "source/prompts/AGENTS.md").read_bytes()
        self.build()
        for target in ("opencode/AGENTS.md", "claude/CLAUDE.md", "codex/AGENTS.md"):
            with self.subTest(target=target):
                self.assertEqual((self.root / "build" / target).read_bytes(), body)

    def test_git_commit_agent_carries_drafting_rules_without_skill_access(self):
        source_body = (self.root / "source/agents/git-commit.md").read_text().split("+++", 2)[2].strip()
        self.build()
        rendered = {
            "claude": (self.root / "build/claude/agents/git-commit.md").read_text(),
            "codex": tomllib.loads(
                (self.root / "build/codex/.codex/agents/git-commit.toml").read_text()
            )["developer_instructions"],
            "opencode": (self.root / "build/opencode/agents/git-commit.md").read_text(),
        }
        for harness, text in rendered.items():
            with self.subTest(harness=harness):
                self.assertIn("## Draft the message", text)
                self.assertIn("```sh\ngit log -10 --format=full\n```", text)
                self.assertIn(source_body, text)
                self.assertNotIn("`git-commit` skill", text)

    def test_unknown_harness_is_rejected(self):
        result = subprocess.run(
            [sys.executable, "build.py", "cursor"], cwd=self.root, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid harness: cursor", result.stderr)

    def test_brainstorm_follows_work_and_provider_options(self):
        brainstorm = self.root / "build/opencode/agents/brainstorm.md"
        for args, model in (
            ((), "openai/gpt-6.3-astra#high"),
            (("--work",), "google-vertex/claude-opus-5-5#high"),
            (("--opencode-provider", "openai"), "openai/gpt-6.3-astra#high"),
            (("--opencode-provider", "opencode"), "opencode/gpt-6.3-astra#high"),
        ):
            with self.subTest(args=args):
                self.build("opencode", *args)
                self.assertIn(f"model: {model}\n", brainstorm.read_text())

    def test_work_provider_override_is_rejected_without_replacing_build(self):
        self.build("opencode", "--work")
        output = self.root / "build"
        original = {path.relative_to(output): path.read_bytes()
                    for path in output.rglob("*") if path.is_file()}
        for provider in ("openai", "opencode"):
            with self.subTest(provider=provider):
                result = subprocess.run(
                    [sys.executable, "build.py", "opencode", "--work",
                     "--opencode-provider", provider],
                    cwd=self.root, capture_output=True, text=True,
                )
                self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertIn("--work cannot be combined with --opencode-provider", result.stderr)
                self.assertEqual(
                    {path.relative_to(output): path.read_bytes()
                     for path in output.rglob("*") if path.is_file()},
                    original,
                )

    def test_github_copilot_is_rejected_without_replacing_build(self):
        self.build("opencode")
        output = self.root / "build"
        original = {path.relative_to(output): path.read_bytes()
                    for path in output.rglob("*") if path.is_file()}
        for args in ((), ("--work",)):
            with self.subTest(args=args):
                result = subprocess.run(
                    [sys.executable, "build.py", "opencode", *args,
                     "--opencode-provider", "github-copilot"],
                    cwd=self.root, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn("invalid choice: 'github-copilot'", result.stderr)
                self.assertEqual(
                    {path.relative_to(output): path.read_bytes()
                     for path in output.rglob("*") if path.is_file()},
                    original,
                )

    def test_shared_skills_and_prompt_modes_exist_for_every_harness(self):
        self.build()
        layouts = {
            "opencode": "skills",
            "claude": "skills",
            "codex": ".agents/skills",
            "antigravity": "skills",
        }
        for harness, directory in layouts.items():
            output = self.root / "build" / harness / directory
            for source in (self.root / "source/skills").glob("*/SKILL.md"):
                with self.subTest(harness=harness, skill=source.parent.name):
                    for resource in source.parent.glob("*.md"):
                        built = (output / source.parent.name / resource.name).read_bytes()
                        original = resource.read_bytes()
                        self.assertNotIn(b"{{models:", built)
                        if b"{{models:" not in original:
                            self.assertEqual(built, original)
            for name in ("brainstorming", "thorough-plan", "code-review"):
                with self.subTest(harness=harness, skill=name):
                    content = (output / name / "SKILL.md").read_text()
                    self.assertIn(f"name: {name}\n", content)
                    self.assertNotIn("{{prompt:", content)
            for retired in ("brainstorm-with-agent", "mode-brainstorm", "using-code-review", "code-full-review",
                            "command-code-full-review", "executing-plans",
                            "subagent-driven-development", "writing-skills", "receiving-code-review",
                            "using-docs-fetcher", "implementation-workflow"):
                with self.subTest(harness=harness, retired=retired):
                    self.assertFalse((output / retired).exists())

    def test_council_skill_gets_its_model_list_for_each_environment(self):
        with (self.root / "source/models.toml").open("rb") as handle:
            council = tomllib.load(handle)["council"]
        skill = self.root / "source/skills/council/SKILL.md"
        skill.chmod(0o444)
        for args, models in (((), council["models"]), (("--work",), council["models_work"])):
            with self.subTest(args=args):
                self.build(*args)
                expected = ", ".join(f"`{model}`" for model in models)
                for path in ("claude/skills", "codex/.agents/skills", "opencode/skills",
                             "antigravity/skills"):
                    text = (self.root / "build" / path / "council/SKILL.md").read_text()
                    self.assertEqual(text, skill.read_text().replace("{{models:council}}", expected))
                    self.assertNotIn("{{models:", text)

    def test_unknown_skill_model_list_fails_without_replacing_build(self):
        self.build()
        before = (self.root / "build/claude/skills/council/SKILL.md").read_bytes()
        skill = self.root / "source/skills/council/SKILL.md"
        skill.write_text(skill.read_text().replace("{{models:council}}", "{{models:missing}}"))
        result = subprocess.run(
            [sys.executable, "build.py"], cwd=self.root, capture_output=True, text=True,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unknown model list: missing", result.stderr)
        self.assertEqual((self.root / "build/claude/skills/council/SKILL.md").read_bytes(), before)

    def test_malformed_model_placeholder_preserves_previous_build(self):
        self.build("claude")
        output = self.root / "build"
        before = {p.relative_to(output): p.read_bytes() for p in output.rglob("*") if p.is_file()}
        page = self.root / "source/skills/catch-up/example.md"
        for token in ("{{models: council}}", "{{models:}}", "{{models:council"):
            with self.subTest(token=token):
                page.write_text("Reviewers: {{models:council}}\nOther: " + token)
                result = subprocess.run(
                    [sys.executable, "build.py", "codex"], cwd=self.root,
                    capture_output=True, text=True,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("Invalid model placeholder", result.stderr)
                self.assertIn("example.md", result.stderr)
                self.assertIn("{{models:<name>}}", result.stderr)
                self.assertEqual(
                    {p.relative_to(output): p.read_bytes() for p in output.rglob("*") if p.is_file()},
                    before,
                )

    def test_brainstorm_models_are_used_by_claude_and_codex(self):
        for args in ((), ("--work",)):
            with self.subTest(args=args):
                self.build(*args)
                claude = self.root / "build/claude/agents/brainstorm.md"
                self.assertIn("model: claude-opus-5-5\n", claude.read_text())
                self.assertIn("effort: high\n", claude.read_text())
                self.assertIn("tools: Read, Glob, Grep\n", claude.read_text())
                for path in ("claude/skills/brainstorming/SKILL.md",
                             "codex/.agents/skills/brainstorming/SKILL.md"):
                    header = (self.root / "build" / path).read_text().split("---", 2)[1]
                    self.assertNotIn("\nmodel:", header)
                agent = self.root / "build/codex/.codex/agents/brainstorm.toml"
                parsed = tomllib.loads(agent.read_text())
                self.assertEqual(parsed["model"], "gpt-6.3-astra")
                self.assertEqual(parsed["model_reasoning_effort"], "high")
                self.assertTrue(parsed["features"]["shell_tool"])
                self.assertNotIn("or running shell commands", parsed["developer_instructions"])
                for text in (claude.read_text(), parsed["description"] + parsed["developer_instructions"]):
                    self.assertIn("Use only when the user explicitly asks for the brainstorm agent.", text)
                    self.assertNotIn("build mode", text)
                    self.assertNotIn("plan mode", text)
                    self.assertNotIn("Ask clarifying questions", text)

    def test_claude_tools_and_effort_match_agent_roles(self):
        self.build("claude")
        for name, tools, effort in (
            ("code-security", "Read, Glob, Grep", True),
            ("brainstorm", "Read, Glob, Grep", True),
            ("docs-fetcher", "WebSearch, WebFetch", False),
            ("git-commit", "Bash, Read, Grep, Glob", False),
        ):
            with self.subTest(agent=name):
                text = (self.root / f"build/claude/agents/{name}.md").read_text()
                header = text.split("---", 2)[1]
                self.assertIn(f"tools: {tools}\n", header)
                self.assertEqual("effort: high\n" in header, effort)

    def test_antigravity_agents_use_only_documented_tools_and_tiers(self):
        # agy 1.5.17 silently drops retired tool names; model takes only tiers.
        self.build("antigravity")
        agents = self.root / "build/antigravity/agents"
        self.assertTrue((agents / "docs-fetcher.md").exists())
        for path in sorted(agents.glob("*.md")):
            with self.subTest(agent=path.stem):
                header = path.read_text().split("---", 2)[1]
                tools = re.findall(r"^  - (\S+)$", header, re.MULTILINE)
                expected = ["search_web"] if path.stem == "docs-fetcher" else ["read_file", "run_command"]
                self.assertEqual(tools, expected)
                # agy 1.5.17's sandbox is per project, not per agent.
                self.assertNotIn("commandExecutionPolicy", header)
                self.assertRegex(header, r"\nmodel: (inherit|flash|pro)\n")
                self.assertIn("\nmainAgent: false\n", header)

    def test_opencode_brainstorm_keeps_interactive_behavior(self):
        self.build("opencode")
        agents = self.root / "build/opencode/agents"
        brainstorm = (agents / "brainstorm.md").read_text()
        header = brainstorm.split("---", 2)[1]
        self.assertIn("mode: primary\n", header)
        self.assertNotIn("action: question\n", header)
        self.assertNotIn("action: subagent\n", header)
        self.assertIn("Select it when you want to brainstorm interactively.", brainstorm)
        self.assertIn("Ask clarifying questions", brainstorm)
        self.assertIn("suggest switching to build mode", brainstorm)

    def test_planning_skill_replaces_opencode_primary_mode(self):
        for args in ((), ("--work",)):
            with self.subTest(args=args):
                self.build(*args)
                self.assertFalse((self.root / "build/opencode/agents/thorough-plan.md").exists())
                for directory in ("codex/.agents/skills", "claude/skills", "opencode/skills"):
                    skills = self.root / "build" / directory
                    self.assertFalse((skills / "mode-thorough-plan").exists())
                    for filename in ("SKILL.md", "feature-record.md"):
                        self.assertEqual(
                            (skills / "thorough-plan" / filename).read_bytes(),
                            (self.root / "source/skills/thorough-plan" / filename).read_bytes(),
                        )

    def test_referenced_shared_skill_support_files_exist(self):
        references = {
            "code-review": ("feedback.md",),
            "systematic-debugging": (
                "root-cause-tracing.md", "defense-in-depth.md", "condition-based-waiting.md",
            ),
        }
        self.build()
        for directory in ("source/skills", "build/codex/.agents/skills",
                          "build/claude/skills", "build/opencode/skills"):
            for skill, filenames in references.items():
                for filename in filenames:
                    with self.subTest(directory=directory, skill=skill, resource=filename):
                        path = self.root / directory / skill / filename
                        self.assertTrue(path.is_file())
                        self.assertTrue(path.read_text().strip())

    def test_skills_do_not_reference_files_outside_their_folder(self):
        self.build()
        for directory in ("source/skills", "build/codex/.agents/skills",
                          "build/claude/skills", "build/opencode/skills"):
            for path in (self.root / directory).rglob("*.md"):
                with self.subTest(path=str(path.relative_to(self.root))):
                    self.assertNotIn("../", path.read_text())

    def test_shipped_skill_length_and_links(self):
        link = re.compile(r"\]\(([^)\s]+)\)")
        # Check what ships, so folders the build skips are not read as skills.
        self.build("claude")
        skills = self.root / "build/claude/skills"
        for skill in sorted(path for path in skills.iterdir() if path.is_dir()):
            with self.subTest(skill=skill.name):
                self.assertLessEqual(len((skill / "SKILL.md").read_text().splitlines()), 500)
            for page in sorted(skill.rglob("*.md")):
                for target in link.findall(page.read_text()):
                    if "://" in target or target.startswith("#"):
                        continue
                    with self.subTest(page=str(page.relative_to(self.root)), target=target):
                        self.assertTrue((page.parent / target.split("#")[0]).is_file())

    def test_opencode_v2_build_has_native_directories_and_no_legacy_agent_fields(self):
        self.build("opencode", "--work")
        output = self.root / "build/opencode"
        for name in ("agents", "skills"):
            self.assertTrue((output / name).is_dir())
        self.assertFalse((output / "commands/code-full-review.md").exists())
        for name in ("agent", "command", "skill"):
            self.assertFalse((output / name).exists())
        for agent in (output / "agents").glob("*.md"):
            with self.subTest(agent=agent.name):
                header = agent.read_text().split("---", 2)[1]
                self.assertNotIn("\npermission:", header)
                self.assertNotIn("\nreasoningEffort:", header)
                self.assertNotIn("\ntemperature:", header)
                self.assertNotIn("google-vertex-anthropic/", header)
        reviewer = (output / "agents/code-security.md").read_text()
        self.assertIn("model: google-vertex/claude-opus-5-5#high\n", reviewer)
        self.assertIn("action: shell\n    resource: \"*\"\n    effect: ask", reviewer)
        commit = (output / "agents/git-commit.md").read_text()
        self.assertIn("model: google-vertex/claude-sonnet-5-5#high\n", commit)
        docs = (output / "agents/docs-fetcher.md").read_text()
        self.assertIn("model: google-vertex/claude-sonnet-5-5#high\n", docs)


if __name__ == "__main__":
    unittest.main()
