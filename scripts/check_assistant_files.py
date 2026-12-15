"""Check skills, agents and automation against docs/standards."""

import re
import sys
from pathlib import Path

import yaml

from repo_docs import UniqueLoader

NPX = re.compile(r"npx\s+(?:--yes|-y)\s+(\S+)")
PINNED = re.compile(r".@\d+\.\d+\.\d+$")
FRONT_MATTER = re.compile(r"\A---\n(.*?)^---[ \t]*$", re.M | re.S)


def check_npx(text, path):
    for package in NPX.findall(text):
        if not PINNED.search(package):
            yield f"{path}: pin npx package {package}"


def check_skill(text, path):
    if len(text.splitlines()) >= 500:
        yield f"{path}: keep under 500 lines"

    match = FRONT_MATTER.match(text)
    if not match:
        yield f"{path}: missing YAML front matter"
        return
    try:
        fields = yaml.load(match[1], Loader=UniqueLoader)
    except (yaml.YAMLError, ValueError) as exc:
        yield f"{path}: invalid YAML front matter: {exc}"
        return
    if not isinstance(fields, dict):
        yield f"{path}: YAML front matter must be a mapping"
        return

    if fields.get("name") != path.parent.name:
        yield f"{path}: name must match the folder"
    description = fields.get("description")
    if not isinstance(description, str) or not 0 < len(description.strip()) <= 1024:
        yield f"{path}: description must be 1 to 1024 characters"


def check(root):
    errors = []
    entries = {}
    for assistant in (root / ".github", root / ".claude"):
        if assistant.is_symlink():
            errors.append(f"{assistant.relative_to(root)}: symlink in skill discovery path")
            continue
        if assistant.name == ".github":
            for workflow in sorted(assistant.glob("workflows/*.yml")):
                if workflow.is_file():
                    errors.extend(check_npx(workflow.read_text(encoding="utf-8"), workflow.relative_to(root)))

        skills = assistant / "skills"
        if skills.is_symlink():
            errors.append(f"{skills.relative_to(root)}: symlink in skill discovery path")
            continue
        for path in sorted(skills.rglob("*")):
            relative = path.relative_to(root)
            if path.is_symlink():
                errors.append(f"{relative}: symlink in skill package")
                continue
            if not path.is_file():
                continue

            text = path.read_text(encoding="utf-8")
            errors.extend(check_npx(text, relative))
            if path.name == "SKILL.md" and path.parent.parent == skills:
                previous = entries.setdefault(path.parent.name, relative)
                if previous != relative:
                    errors.append(f"{relative}: duplicate skill entry also found at {previous}")
                errors.extend(check_skill(text, relative))
    return errors


if __name__ == "__main__":
    errors = check(Path(__file__).resolve().parents[1])
    for error in errors:
        print(error)
    print("assistant files: FAILED" if errors else "assistant files: OK")
    sys.exit(1 if errors else 0)
