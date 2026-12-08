"""Stop documents gaining semicolons and em dashes (see the plain-writing skill).

The baseline holds what each document already had. A document may not exceed it,
and a new document starts at none. Use --write to lower it after a clean-up.
It checks punctuation only, not whether a reader can follow the document.
"""

import json
import re
import sys

from repo_docs import ROOT, finish

BASELINE = ROOT / "scripts/plain_writing_baseline.json"
SCOPE = ("*.md", "architecture/**/*.md", "template/*.md")
GENERATED = "Do not edit by hand"
NOT_PROSE = (
    r"\A---\n.*?\n---\n",
    r"(?ms)^[ \t]*(`{3,}|~{3,}).*?^[ \t]*\1[ \t]*$",
    r"`[^`\n]*`",
    r"\]\([^)\s]*\)",
    r"<https?://[^>]*>|https?://\S+",
    r"&#?\w+;",
)


def count(text):
    for pattern in NOT_PROSE:
        flags = re.S if pattern.startswith(r"\A") else 0
        text = re.sub(pattern, " ", text, flags=flags)
    return text.count(";") + text.count("—")


def errors(counts, baseline):
    return [
        f"{path}: {n} semicolons or em dashes in prose, {baseline.get(path, 0)} allowed"
        for path, n in sorted(counts.items())
        if n > baseline.get(path, 0)
    ]


def counts():
    found = {}
    for pattern in SCOPE:
        for path in sorted(ROOT.glob(pattern)):
            text = path.read_text(encoding="utf-8")
            if GENERATED not in text[:1000]:
                found[path.relative_to(ROOT).as_posix()] = count(text)
    return found


def main():
    now = counts()
    old = json.loads(BASELINE.read_text()) if BASELINE.exists() else None
    if "--write" in sys.argv:
        # Only ever lowers, except for the first write.
        new = {p: n if old is None else min(n, old.get(p, 0)) for p, n in now.items()}
        BASELINE.write_text(
            json.dumps({p: n for p, n in new.items() if n}, indent=1, sort_keys=True) + "\n"
        )
        old = json.loads(BASELINE.read_text())
    finish(errors(now, old or {}), "plain writing")


if __name__ == "__main__":
    main()
