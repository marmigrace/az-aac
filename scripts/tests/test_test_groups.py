"""Every deployable register row has a test group code, and setup-groups.sh knows each code."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
KIT = ROOT / "infra/tests/azure"


def listed():
    rows = [line.split() for line in (KIT / "test-groups.txt").read_text().splitlines() if line.strip() and not line.startswith("#")]
    return {r[0]: (r[1] if len(r) > 1 else None) for r in rows}, [r[0] for r in rows]


def test_every_deployable_row_has_a_test_group_code():
    rows = yaml.safe_load((ROOT / "architecture/resource-coverage.yaml").read_text())["resources"]
    assert [r["name"] for r in rows if r.get("deployable") and not r.get("test_group")] == []


def test_the_group_list_matches_the_register_codes_in_register_order():
    rows = yaml.safe_load((ROOT / "architecture/resource-coverage.yaml").read_text())["resources"]
    codes = list(dict.fromkeys(r["test_group"] for r in rows if r.get("deployable")))
    assert listed()[1] == codes


def test_a_covered_code_names_a_service_that_setup_already_makes_a_group_for():
    lib = (KIT / "lib.sh").read_text()
    known = set(re.search(r'^SERVICES="([^"]*)"', lib, re.M).group(1).split()) | set(
        re.search(r'^ACCESS_ONLY="([^"]*)"', lib, re.M).group(1).split())
    assert {s for s in listed()[0].values() if s} <= known
