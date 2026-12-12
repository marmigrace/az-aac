import copy
import datetime
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_overlay  # noqa: E402
import release_manifest as release  # noqa: E402
from repo_docs import ROOT, load_yaml  # noqa: E402

AS_OF = datetime.date(2026, 12, 12)
DEFINITION = ROOT / "architecture/releases/azure-foundation.yaml"


@pytest.fixture(scope="module")
def index():
    return check_overlay.Index()


@pytest.fixture(scope="module")
def manifest(index):
    status, messages, files = release.build(DEFINITION, index, AS_OF)
    assert (status, messages) == ("VALID", [])
    return json.loads(files["manifest.json"])


def write_definition(tmp_path, edit):
    data = copy.deepcopy(load_yaml(DEFINITION))
    edit(data)
    path = tmp_path / "release.yaml"
    path.write_text(json.dumps(data))
    return path


def test_the_committed_manifest_and_matrix_are_current(index):
    _, _, files = release.build(DEFINITION, index, AS_OF)
    for name, text in files.items():
        assert (ROOT / "architecture/releases/azure-foundation" / name).read_text(encoding="utf-8") == text, name


def test_only_a_passed_as_built_row_counts_as_azure_tested():
    req = {"design_check": None, "policy_controls": [], "proven_by": ["architecture/runbooks/x.md"]}
    assert release.level_of(req, "passed (hub side)") == "azure tested"
    assert release.level_of(req, "not checked as built: no route table") == "guidance"
    assert release.level_of(req, None) == "guidance"
    assert release.level_of(req, "SKIP") == "guidance"
    assert release.level_of(dict(req, proven_by=["infra/x/tests/a.tftest.hcl"]), None) == "offline validated"


def test_no_requirement_is_called_end_to_end_verified(manifest):
    assert manifest["maturity"]["end_to_end_verified"] == 0
    assert {r["maturity"] for r in manifest["requirements"]} <= set(release.LEVELS)


def test_the_live_test_is_not_run_and_the_release_is_offline_only(manifest):
    assert manifest["live_test"]["status"] == "NOT RUN"
    assert manifest["maturity"]["release"] == "offline validated"


def test_azure_outcomes_are_read_from_the_evidence_file(manifest):
    rows = {r["id"]: r for r in manifest["requirements"]}
    assert rows["HUB-STD-002"]["maturity"] == "azure tested"
    assert rows["HUB-STD-002"]["azure_evidence"] == "infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md"
    assert rows["HUB-STD-016"]["maturity"] == "guidance"
    assert rows["HUB-STD-016"]["azure_outcome"].startswith("not checked as built")


def test_every_pillar_is_present_with_a_status(manifest):
    assert set(manifest["pillars"]) == set(release.PILLARS.values())
    assert all(p["status"] in {"GAP", "PARTIAL", "NOT RUN"} for p in manifest["pillars"].values())


def test_pins_come_from_the_lock_file_and_module(manifest):
    assert manifest["pins"]["providers"]["hashicorp/azurerm"] == "4.81.0"
    assert manifest["pins"]["avm_modules"] == {"Azure/avm-res-network-virtualnetwork/azurerm": "0.23.0"}


def test_a_missing_pillar_note_fails(index, tmp_path):
    path = write_definition(tmp_path, lambda d: d["pillar_notes"].pop("Reliability"))
    status, messages, files = release.build(path, index, AS_OF)
    assert status == "FAIL" and files is None and "Reliability has no note" in messages[0]


def test_a_missing_live_test_plan_fails(index, tmp_path):
    path = write_definition(tmp_path, lambda d: d.update(live_test_plan="architecture/releases/nope.md"))
    status, _, files = release.build(path, index, AS_OF)
    assert status == "FAIL" and files is None


def test_a_blocked_overlay_gives_no_manifest(index, tmp_path):
    path = write_definition(tmp_path, lambda d: d.update(overlay="overlay/example"))
    status, messages, files = release.build(path, index, AS_OF)
    assert status == "BLOCKED" and files is None and messages


def test_an_expired_exception_stops_the_release(index):
    status, messages, files = release.build(DEFINITION, index, datetime.date(2027, 7, 1))
    assert status == "FAIL" and files is None
    assert any("ORG-EXC-001 expired" in m for m in messages)


def test_the_as_built_parser_reads_only_requirement_rows():
    text = "| Requirement | Outcome |\n| --- | --- |\n| HUB-STD-002 | passed |\n| 6 | lock | SKIP | x |\n"
    assert release.as_built(text) == {"HUB-STD-002": "passed"}
