"""Check README.md headings against the documentation standard.

The standard follows standard-readme with this repository's own section order.
Anchors and relative links are checked separately by lychee.
"""

import re
import sys
from pathlib import Path

SECTIONS = [
    "Overview",
    "Prerequisites",
    "Install",
    "Usage",
    "Repository Structure",
    "Testing",
    "Contributing",
    "Security",
    "Licence",
]


def check(text):
    prose = re.sub(r"^```.*?^```", "", text, flags=re.M | re.S)
    errors = []
    if not prose.startswith("# "):
        errors.append("must start with a '# ' title")
    headings = re.findall(r"^## (.+?)\s*$", prose, flags=re.M)
    expected = SECTIONS
    if len(text.splitlines()) > 100:
        expected = ["Table of Contents", *SECTIONS]
    if headings != expected:
        errors.append(f"'## ' headings must be {expected}, found {headings}")
    return errors


if __name__ == "__main__":
    readme = Path(__file__).resolve().parents[1] / "README.md"
    errors = check(readme.read_text(encoding="utf-8"))
    for error in errors:
        print(f"README.md: {error}")
    print("readme: FAILED" if errors else "readme: OK")
    sys.exit(1 if errors else 0)
