"""Tests for the README structure check."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_readme import check  # noqa: E402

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


def readme(sections=SECTIONS, extra_lines=0):
    body = "".join(f"## {name}\n\nText.\n\n" for name in sections)
    return "# Title\n\nSummary.\n\n" + "line\n" * extra_lines + body


class CheckReadmeTests(unittest.TestCase):
    def test_accepts_the_standard_order(self):
        self.assertEqual(check(readme()), [])

    def test_rejects_sections_out_of_order(self):
        sections = SECTIONS[:]
        sections[0], sections[1] = sections[1], sections[0]
        self.assertTrue(check(readme(sections)))

    def test_long_readme_needs_a_table_of_contents(self):
        self.assertTrue(check(readme(extra_lines=100)))
        sections = ["Table of Contents", *SECTIONS]
        self.assertEqual(check(readme(sections, extra_lines=100)), [])
