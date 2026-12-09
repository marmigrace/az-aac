#!/usr/bin/env python3
"""Check that this repository's skills match skills-lock.json, offline.

Skills are written once, in marmigrace/engineering-guide, and copied here.
skills-lock.json (skills CLI v2 format) pins each copy to a guide commit and a
content hash: sha256 over the skill folder's files sorted by path, each fed as
path NUL length NUL content, CRLF normalised to LF, metadata.json skipped.
This matches the skills CLI 1.10.1, so `npx skills` and this script agree.

  python3 scripts/check_skills_lock.py              check (no network)
  python3 scripts/check_skills_lock.py --pull DIR   refresh every locked skill
      from a local engineering-guide clone DIR at the pinned commit

Never edit a copy here: change the skill in the guide, move the pin, pull.
"""
from __future__ import annotations

import hashlib
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = "skills-lock.json"
SKILL_DIRS = ("skills", ".claude/skills", ".github/skills", ".agents/skills")
EXCLUDE_FILES = {"metadata.json"}
EXCLUDE_DIRS = {".git", "__pycache__", "__pypackages__"}


def folder_hash(folder: Path) -> str:
    files = []
    for path in folder.rglob("*"):
        rel = path.relative_to(folder)
        if any(part in EXCLUDE_DIRS for part in rel.parts[:-1]) or not path.is_file():
            continue
        if path.name in EXCLUDE_FILES:
            continue
        content = path.read_bytes()
        if b"\0" not in content and b"\r\n" in content:
            content = content.replace(b"\r\n", b"\n")
        files.append((rel.as_posix().encode(), content))
    digest = hashlib.sha256()
    for rel, content in sorted(files):
        digest.update(rel + b"\0" + str(len(content)).encode() + b"\0" + content)
    return digest.hexdigest()


def copies(root: Path, name: str) -> list[Path]:
    return [root / base / name for base in SKILL_DIRS if (root / base / name / "SKILL.md").is_file()]


def load(root: Path) -> dict:
    return json.loads((root / LOCK).read_text(encoding="utf-8"))


def check(root: Path = ROOT) -> list[str]:
    if not (root / LOCK).exists():
        return []
    lock = load(root)
    skills = lock.get("skills", {})
    problems = [] if lock.get("version") == 2 else [f"{LOCK}: expected version 2"]
    for name, entry in sorted(skills.items()):
        if len(entry.get("commit", "")) != 40:
            problems.append(f"{name}: lock entry needs a full 40-character commit")
        found = copies(root, name)
        if not found:
            problems.append(f"{name}: locked but no copy in {', '.join(SKILL_DIRS)}")
        for folder in found:
            if folder_hash(folder) != entry.get("computedHash"):
                problems.append(f"{folder.relative_to(root).as_posix()}: differs from {LOCK}; edit the skill in engineering-guide, not here")
    for base in SKILL_DIRS:
        for skill_md in sorted((root / base).glob("*/SKILL.md")):
            if skill_md.parent.name not in skills:
                problems.append(f"{base}/{skill_md.parent.name}: not in {LOCK}")
    return problems


def pull(guide: Path, root: Path = ROOT) -> None:
    for name, entry in sorted(load(root).get("skills", {}).items()):
        src = entry["skillPath"].rsplit("/", 1)[0]
        tar = subprocess.run(["git", "-C", str(guide), "archive", entry["commit"], src],
                             check=True, capture_output=True).stdout
        for folder in copies(root, name) or [root / SKILL_DIRS[0] / name]:
            for old in sorted(folder.rglob("*"), reverse=True):
                old.unlink() if old.is_file() or old.is_symlink() else old.rmdir()
            folder.mkdir(parents=True, exist_ok=True)
            with tarfile.open(fileobj=io.BytesIO(tar)) as archive:
                for member in archive.getmembers():
                    if member.isfile():
                        target = folder / member.name[len(src) + 1:]
                        target.parent.mkdir(parents=True, exist_ok=True)
                        target.write_bytes(archive.extractfile(member).read())
                        target.chmod(member.mode & 0o777)
        print(f"pulled {name} at {entry['commit'][:7]}")


def main(argv: list[str]) -> int:
    if argv[:1] == ["--pull"] and len(argv) == 2:
        pull(Path(argv[1]))
    problems = check()
    for problem in problems:
        print(f"FAIL {problem}")
    if not problems:
        print(f"OK skills match {LOCK}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
