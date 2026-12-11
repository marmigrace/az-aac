"""Terraform is the only orchestration tool: the word must not appear in these folders.

The revisit trigger is recorded in docs/standards/terraform-orchestration.md,
which is outside the folders checked here.
"""

import re
import subprocess

from repo_docs import ROOT, finish

SCOPE = ("architecture/", "template/", ".claude/", "infra/", ".github/")
WORD = re.compile("terragrunt", re.IGNORECASE)


def in_scope(name):
    return name.startswith(SCOPE)


def hits(text):
    """Line numbers that contain the word."""
    return [number for number, line in enumerate(text.splitlines(), 1) if WORD.search(line)]


def errors():
    listed = subprocess.run(
        ["git", "ls-files", "-co", "--exclude-standard"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    found = []
    for name in listed:
        path = ROOT / name
        if not in_scope(name) or not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue  # binary files
        found += [f"{name}:{line}: Terragrunt is not used here; say Terraform root" for line in hits(text)]
    return found


def main():
    finish(errors(), "no Terragrunt")


if __name__ == "__main__":
    main()
