"""Tests for the skill, agent and workflow authoring check."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_assistant_files import check  # noqa: E402

SKILL = "---\nname: my-skill\ndescription: Use when testing.\n---\n"
CLAUDE_SKILL = ".claude/skills/my-skill/SKILL.md"
COPILOT_SKILL = ".github/skills/my-skill/SKILL.md"


class CheckAssistantFilesTests(unittest.TestCase):
    def run_check(self, files, symlinks=None):
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            for name, target in (symlinks or {}).items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.symlink_to(Path(tmp) / target)
            return check(Path(tmp))

    def test_rejects_an_unpinned_npx_package(self):
        workflow = "run: npx --yes some-linter\n"
        self.assertTrue(self.run_check({".github/workflows/x.yml": workflow}))

    def test_rejects_a_skill_name_that_differs_from_its_folder(self):
        skill = "---\nname: other\ndescription: Use when testing.\n---\n"
        self.assertTrue(self.run_check({".github/skills/my-skill/SKILL.md": skill}))

    def test_accepts_yaml_description_and_repository_links(self):
        skill = SKILL.replace("description: Use when testing.", "description: >-\n  Use when testing.")
        skill += "[Instructions](../../../AGENTS.md)\n"
        self.assertEqual(self.run_check({CLAUDE_SKILL: skill, "AGENTS.md": "# Rules\n"}), [])

    def test_rejects_malformed_yaml_and_non_string_description(self):
        for description in ("'unclosed", "123", "[description]"):
            with self.subTest(description=description):
                skill = SKILL.replace("Use when testing.", description)
                errors = self.run_check({CLAUDE_SKILL: skill})
                self.assertTrue(errors)
                self.assertIn(CLAUDE_SKILL, errors[0])

    def test_rejects_duplicate_yaml_keys(self):
        skill = SKILL.replace("name: my-skill", "name: discarded\nname: my-skill")
        errors = self.run_check({CLAUDE_SKILL: skill})
        self.assertTrue(any("duplicate YAML key" in error for error in errors), errors)

    def test_rejects_duplicate_entries_across_skill_roots(self):
        errors = self.run_check({CLAUDE_SKILL: SKILL, COPILOT_SKILL: SKILL})
        self.assertTrue(
            any(CLAUDE_SKILL in error and COPILOT_SKILL in error for error in errors), errors,
        )

    def test_rejects_symlinked_skill_roots_and_package_members(self):
        package = ".claude/skills/my-skill"
        for link, target in (
            (".claude", "outside"),
            (".claude/skills", "outside"),
            (package, "outside"),
            (CLAUDE_SKILL, "outside/SKILL.md"),
            (f"{package}/references/missing.md", "missing.md"),
        ):
            with self.subTest(link=link):
                errors = self.run_check({"outside/SKILL.md": SKILL}, {link: target})
                self.assertTrue(any(link in error and "symlink" in error for error in errors), errors)

    def test_checks_nested_skill_files_for_unpinned_npx(self):
        errors = self.run_check({
            CLAUDE_SKILL: SKILL,
            ".claude/skills/my-skill/references/example.md": "npx --yes some-linter\n",
        })
        self.assertTrue(any("pin npx package some-linter" in error for error in errors), errors)
