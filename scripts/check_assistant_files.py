"""Check skills, agents and automation against docs/standards."""

import re
import sys
from pathlib import Path

NPX = re.compile(r"npx\s+(?:--yes|-y)\s+(\S+)")
PINNED = re.compile(r".@\d+\.\d+\.\d+$")


def front_matter(text):
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    pairs = re.findall(r"^([A-Za-z-]+):[ \t]*(.*)$", match[1] if match else "", re.M)
    return {key: value.strip() for key, value in pairs}


def check(root):
    errors = []
    for pattern in (".github/workflows/*.yml", ".github/skills/**/*", ".claude/skills/**/*"):
        for path in sorted(root.glob(pattern)):
            if not path.is_file():
                continue
            for package in NPX.findall(path.read_text(encoding="utf-8")):
                if not PINNED.search(package):
                    errors.append(f"{path.relative_to(root)}: pin npx package {package}")
    for pattern in (".github/skills/*/SKILL.md", ".claude/skills/*/SKILL.md"):
        for path in sorted(root.glob(pattern)):
            text = path.read_text(encoding="utf-8")
            fields = front_matter(text)
            name = path.relative_to(root)
            if fields.get("name") != path.parent.name:
                errors.append(f"{name}: name must match the folder")
            if not 0 < len(fields.get("description", "")) <= 1024:
                errors.append(f"{name}: description must be 1 to 1024 characters")
            if len(text.splitlines()) >= 500:
                errors.append(f"{name}: keep under 500 lines")
    return errors


if __name__ == "__main__":
    errors = check(Path(__file__).resolve().parents[1])
    for error in errors:
        print(error)
    print("assistant files: FAILED" if errors else "assistant files: OK")
    sys.exit(1 if errors else 0)
