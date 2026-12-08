import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_plain_writing as check  # noqa: E402


def test_counts_prose_marks_only():
    text = (
        "---\na: b; c\n---\n"
        "One; two — three.\n"
        "`x; y` and [a](https://e.test/;p) and &nbsp; stay free.\n"
        "```sh\nls; pwd\n```\n"
        "````markdown\n```\na; b\n```\n````\n"
        "| cell; here |\n"
    )
    assert check.count(text) == 3


def test_ratchet():
    baseline = {"old.md": 2}
    assert check.errors({"old.md": 2, "clean.md": 0}, baseline) == []
    assert check.errors({"old.md": 1}, baseline) == []
    assert check.errors({"old.md": 3}, baseline) == [
        "old.md: 3 semicolons or em dashes in prose, 2 allowed"
    ]
    assert check.errors({"new.md": 1}, baseline) == [
        "new.md: 1 semicolons or em dashes in prose, 0 allowed"
    ]
