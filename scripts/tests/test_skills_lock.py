import hashlib
import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("check_skills_lock", REPO / "scripts/check_skills_lock.py")
csl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(csl)


class SkillsLockTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp)

    def make(self, files, base="skills"):
        folder = self.tmp / base / "demo"
        for rel, data in files.items():
            (folder / rel).parent.mkdir(parents=True, exist_ok=True)
            (folder / rel).write_bytes(data)
        lock = {"version": 2, "skills": {"demo": {"commit": "a" * 40, "computedHash": csl.folder_hash(folder)}}}
        (self.tmp / csl.LOCK).write_text(json.dumps(lock))
        return folder

    def test_this_repository_matches_its_lock(self):
        self.assertEqual(csl.check(REPO), [])

    def test_hash_matches_skills_cli_algorithm(self):
        folder = self.make({"SKILL.md": b"hi\n"})
        self.assertEqual(csl.folder_hash(folder), hashlib.sha256(b"SKILL.md\x003\x00hi\n").hexdigest())

    def test_metadata_and_crlf_are_ignored(self):
        folder = self.make({"SKILL.md": b"a\nb\n"})
        (folder / "SKILL.md").write_bytes(b"a\r\nb\r\n")
        (folder / "metadata.json").write_bytes(b"{}")
        self.assertEqual(csl.check(self.tmp), [])

    def test_hand_edit_fails(self):
        folder = self.make({"SKILL.md": b"x\n"}, base=".claude/skills")
        (folder / "SKILL.md").write_bytes(b"edited\n")
        self.assertIn("differs from skills-lock.json", csl.check(self.tmp)[0])

    def test_unlocked_skill_fails(self):
        self.make({"SKILL.md": b"x\n"})
        stray = self.tmp / "skills/stray/SKILL.md"
        stray.parent.mkdir()
        stray.write_text("x")
        self.assertIn("skills/stray: not in skills-lock.json", csl.check(self.tmp))

    def test_missing_copy_fails(self):
        folder = self.make({"SKILL.md": b"x\n"})
        shutil.rmtree(folder)
        self.assertIn("locked but no copy", csl.check(self.tmp)[0])


if __name__ == "__main__":
    unittest.main()
