"""Tests for the skill, agent and workflow authoring check."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_assistant_files import check  # noqa: E402


class CheckAssistantFilesTests(unittest.TestCase):
    def run_check(self, files):
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in files.items():
                path = Path(tmp) / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding="utf-8")
            return check(Path(tmp))

    def test_rejects_an_unpinned_npx_package(self):
        workflow = "run: npx --yes some-linter\n"
        self.assertTrue(self.run_check({".github/workflows/x.yml": workflow}))

    def test_rejects_a_skill_name_that_differs_from_its_folder(self):
        skill = "---\nname: other\ndescription: Use when testing.\n---\n"
        self.assertTrue(self.run_check({".github/skills/my-skill/SKILL.md": skill}))
