"""Check the 13 December standards review against the published catalogue."""

import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from repo_docs import load_yaml

STANDARDS = ROOT / "architecture/standards"
REPORT = ROOT / "docs/architecture/resource-standards-delivery/medium-findings.md"


class MediumReconciliation(unittest.TestCase):
    def test_each_finding_has_a_published_target(self):
        rows = re.findall(r"^\| (\S+) \| .*?standards/([a-z0-9-]+)\.md", REPORT.read_text(), re.M)
        self.assertEqual(62, len(rows))
        self.assertEqual(62, len({key for key, _ in rows}))
        self.assertEqual(53, sum(key.startswith("R-") for key, _ in rows))
        for key, name in rows:
            with self.subTest(key=key):
                page = (STANDARDS / (name + ".md")).read_text()
                if key.startswith("R-"):
                    standard = load_yaml(STANDARDS / (name + ".yaml"))
                    requirements = standard.get("requirements", standard.get("musts"))
                    row = next(r for r in requirements if r["id"] == key[2:])
                    self.assertTrue(row["gap"].strip())
                    self.assertIn(row["gap"], page)
                elif key in ("SAN", "LUS"):
                    self.assertIn("**Stop · ", page)
                elif key == "SCOPE":
                    self.assertIn("Temporary storage is excluded.", page)

    def test_messaging_authentication_has_specific_proof(self):
        for service, prefix in (("event-hubs", "EH"), ("service-bus", "SB")):
            standard = load_yaml(STANDARDS / (service + ".yaml"))
            row = next(r for r in standard["requirements"] if r["id"] == prefix + "-STD-004")
            self.assertEqual("GR-004", row["checked_by"])
            self.assertTrue(any(p.endswith("/GR_004_test.rego") for p in row["proven_by"]))
            self.assertFalse(any("tls" in p.lower() for p in row["proven_by"]))
