"""Small end-to-end checks; every write stays in a temporary repository copy."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest


REPO = Path(__file__).resolve().parents[1]


class AuthoringTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        shutil.copytree(REPO / "source", self.root / "source")
        for name in ("build.py", "renderers.py", "new.py", "THIRD_PARTY_NOTICES.md"):
            shutil.copy2(REPO / name, self.root / name)

    def cli(self, *args, success=True):
        result = subprocess.run(
            [sys.executable, *args], cwd=self.root, capture_output=True, text=True
        )
        self.assertEqual(result.returncode == 0, success, result.stdout + result.stderr)
        return result

    def test_one_agent_builds_for_all_harnesses(self):
        description = 'Review queries: include "slow" queries # database'
        self.cli("new.py", "agent", "database-review", "--description", description)
        source = self.root / "source/agents/database-review.md"
        body = 'Check C:\\queries and the literal delimiter """.\n{{include:_example.md}}'
        (self.root / "source/prompts/_example.md").write_text("Explain the result.")
        _, metadata, _ = source.read_text().split("+++", 2)
        self.assertNotIn("harnesses", tomllib.loads(metadata))
        source.write_text(f"+++{metadata}+++\n\n{body}")
        models = self.root / "source/models.toml"
        models.write_text(models.read_text().replace('antigravity = "Gemini 4 Neon"', 'antigravity = "pro"'))
        self.cli("build.py")
        codex = self.root / "build/codex/.codex/agents/database-review.toml"
        rendered = tomllib.loads(codex.read_text())
        self.assertEqual(rendered["description"], description)
        self.assertEqual(rendered["developer_instructions"].strip(),
                         body.replace("{{include:_example.md}}", "Explain the result."))
        claude = self.root / "build/claude/agents/database-review.md"
        opencode = self.root / "build/opencode/agents/database-review.md"
        antigravity = self.root / "build/antigravity/agents/database-review.md"
        self.assertIn("model: pro\n", antigravity.read_text())
        for path in (claude, opencode, antigravity):
            line = next(line for line in path.read_text().splitlines() if line.startswith("description: "))
            self.assertEqual(json.loads(line.removeprefix("description: ")), description)
        self.assertIn("tools: Read, Glob, Grep\n", claude.read_text())

    def test_new_agent_notes_default_tools_where_they_are_limited(self):
        note = "new agents get default tools"
        self.assertIn(note, self.cli("new.py", "agent", "default-targets").stdout)
        self.assertIn(note, self.cli("new.py", "agent", "on-antigravity",
                                     "--harness", "antigravity").stdout)
        self.assertNotIn(note, self.cli("new.py", "agent", "codex-only",
                                        "--harness", "codex").stdout)

    def test_selected_harnesses_and_shared_skill_folder(self):
        self.cli("new.py", "agent", "database-review", "--harness", "claude")
        self.cli("new.py", "skill", "database-debugging")
        skill = self.root / "source/skills/database-debugging"
        (skill / "example.sql").write_text("EXPLAIN SELECT 1;\n")
        self.cli("build.py")
        self.assertTrue((self.root / "build/claude/agents/database-review.md").exists())
        self.assertFalse((self.root / "build/opencode/agents/database-review.md").exists())
        self.assertFalse((self.root / "build/codex/.codex/agents/database-review.toml").exists())
        for target in ("claude/skills", "opencode/skills", "codex/.agents/skills"):
            for path in skill.iterdir():
                self.assertEqual(path.read_bytes(), (self.root / "build" / target / skill.name / path.name).read_bytes())
        self.cli("build.py", "claude")
        self.assertEqual([p.name for p in (self.root / "build").iterdir()], ["claude"])

    def test_creation_refuses_overwrites_and_bad_names_or_profiles(self):
        for kind, relative in (("agent", "source/agents/example.md"), ("skill", "source/skills/example/SKILL.md")):
            self.cli("new.py", kind, "example")
            path = self.root / relative
            original = path.read_bytes()
            self.cli("new.py", kind, "example", success=False)
            self.assertEqual(path.read_bytes(), original)
            self.cli("new.py", kind, "../outside", success=False)
        self.cli("new.py", "agent", "missing-profile", "--profile", "missing", success=False)
        self.assertFalse((self.root / "source/agents/missing-profile.md").exists())
        self.cli("new.py", "agent", "brainstorm", success=False)
        self.cli("new.py", "skill", "brainstorming", success=False)
        self.cli("new.py", "skill", "invalid", "--description", "Use <input>", success=False)
        self.assertFalse((self.root / "source/skills/invalid").exists())

    def test_retired_primary_name_can_be_used_for_a_shared_subagent(self):
        self.cli("new.py", "agent", "thorough-plan")
        self.cli("build.py")
        self.assertTrue((self.root / "build/claude/agents/thorough-plan.md").exists())
        opencode = (self.root / "build/opencode/agents/thorough-plan.md").read_text()
        self.assertIn("mode: subagent\n", opencode)
        self.assertIn("action: question\n", opencode)
        self.assertIn("action: subagent\n", opencode)

    def test_failed_build_preserves_previous_output(self):
        self.cli("build.py")
        output = self.root / "build"

        def snapshot():
            return {p.relative_to(output): p.read_bytes()
                    for p in output.rglob("*") if p.is_file()}

        original = snapshot()
        metadata = '+++\ndescription = "Example"\nmodel_profile = "deep_review"\n+++\n\n'
        (self.root / "source/prompts/_cycle.md").write_text("{{include:_cycle.md}}")
        cases = (
            ("broken", "no frontmatter", "expected +++ TOML frontmatter"),
            ("broken", metadata + "{{include:missing.md}}", "Missing prompt include"),
            ("broken", metadata + "{{include:_cycle.md}}", "Recursive prompt include"),
            ("broken", metadata.replace('"deep_review"', '"missing"') + "Body", "Unknown model profile"),
        )
        for name, content, error in cases:
            with self.subTest(agent=name, error=error):
                path = self.root / "source/agents" / f"{name}.md"
                path.write_text(content)
                result = self.cli("build.py", success=False)
                self.assertIn(error, result.stderr)
                self.assertEqual(snapshot(), original)
                path.unlink()

    def test_unicode_descriptions_are_portable_yaml(self):
        description = "Review queries 🔍\u0085\u2028\u2029"
        expected = 'description: "Review queries 🔍\\u0085\\u2028\\u2029"\n'
        self.cli("new.py", "agent", "unicode-agent", "--description", description)
        self.cli("new.py", "skill", "unicode-skill", "--description", description)
        self.cli("build.py")

        targets = (
            "claude/agents/unicode-agent.md",
            "opencode/agents/unicode-agent.md",
            "claude/skills/unicode-skill/SKILL.md",
            "opencode/skills/unicode-skill/SKILL.md",
            "codex/.agents/skills/unicode-skill/SKILL.md",
        )
        for target in targets:
            with self.subTest(target=target):
                self.assertIn(expected, (self.root / "build" / target).read_text())
        codex = self.root / "build/codex/.codex/agents/unicode-agent.toml"
        self.assertEqual(tomllib.loads(codex.read_text())["description"], description)

    def test_skill_names_that_yaml_would_coerce_are_quoted(self):
        for name in ("on", "123"):
            self.cli("new.py", "skill", name, "--description", "Review queries: check #1")
        self.cli("build.py", "codex")
        for name in ("on", "123"):
            path = self.root / "build/codex/.agents/skills" / name / "SKILL.md"
            self.assertEqual(json.loads(path.read_text().splitlines()[1].removeprefix("name: ")), name)

    def test_invalid_skill_preserves_previous_build(self):
        self.cli("build.py", "claude")
        output = self.root / "build/claude/skills/code-review/SKILL.md"
        original = output.read_bytes()
        skill = self.root / "source/skills/example"
        skill.mkdir()
        header = "---\nname: example\ndescription: Read logs\n---\n"
        for content in (
            None,
            header + "  \n",
            header.replace("name: example", "name: other") + "Body",
            header.replace("Read logs", '""') + "Body",
            header.replace("Read logs", "true") + "Body",
            header.replace("Read logs", "Query: logs") + "Body",
            header.replace("Read logs", "x" * 1025) + "Body",
            header.replace("Read logs", "Read logs\nname: example") + "Body",
            header.replace("Read logs", "Read logs\ntools: all") + "Body",
            header.rstrip("-\n") + "\nBody",
            header + "See [details](missing.md).",
            header + "See [details](../code-review/feedback.md).",
        ):
            with self.subTest(content=content):
                if content is not None:
                    (skill / "SKILL.md").write_text(content)
                result = self.cli("build.py", "codex", success=False)
                self.assertIn("example/SKILL.md", result.stderr)
                self.assertEqual(output.read_bytes(), original)
                self.assertFalse((self.root / "build/codex").exists())

    def test_finder_metadata_does_not_become_an_agent(self):
        (self.root / "source/agents/.DS_Store").write_bytes(b"\x00\xffFinder metadata")
        self.cli("build.py")
        self.assertFalse((self.root / "build/claude/agents/.DS_Store").exists())


if __name__ == "__main__":
    unittest.main()
