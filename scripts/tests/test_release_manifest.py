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
    assert release.level_of(dict(req, set_by="infra/terraform/modules/x"), None, "root") == "buildable"


def test_no_requirement_is_called_end_to_end_verified(manifest):
    assert manifest["maturity"]["end_to_end_verified"] == 0
    assert {r["maturity"] for r in manifest["requirements"]} <= set(release.LEVELS)


def test_the_live_test_is_not_run_and_the_release_is_offline_only(manifest):
    assert manifest["live_test"]["status"] == "NOT RUN"
    assert "No end-to-end test" in manifest["maturity"]["statement"]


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
    lock = (ROOT / "infra/terraform/environments/reference-landing-zone/.terraform.lock.hcl").read_text()
    for name, version in manifest["pins"]["providers"].items():
        assert f'provider "registry.terraform.io/{name}" {{\n  version     = "{version}"' in lock
    module = (ROOT / "infra/terraform/modules/networking/virtual-network/main.tf").read_text()
    assert manifest["pins"]["avm_modules"]
    assert all(f'version = "{v}"' in module for v in manifest["pins"]["avm_modules"].values())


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


def with_proof(index, monkeypatch, standard, **change):
    """Point the capability row for a standard at changed proof data."""
    rows = copy.deepcopy(index.capabilities)
    row = next(r for r in rows.values() if r.get("standard") == standard)
    for key, value in change.items():
        if key in ("evidence", "result"):
            row["azure_proof"][key] = value
        else:
            row[key] = value
    monkeypatch.setattr(index, "capabilities", rows)


HUB = "architecture/standards/hub-spoke-platform.yaml"
ROOT_TF = "infra/terraform/environments/reference-landing-zone"


def test_a_kit_that_builds_another_root_does_not_count(index, monkeypatch):
    _, outcomes, note = release.evidence_for("architecture/standards/virtual-network.yaml", index, ROOT_TF)
    assert outcomes == {} and "not this composition" in note
    with_proof(index, monkeypatch, HUB, kit="virtual-network")
    _, outcomes, note = release.evidence_for(HUB, index, ROOT_TF)
    assert outcomes == {} and "not this composition" in note


def test_a_missing_evidence_file_is_named_not_hidden(index, monkeypatch):
    with_proof(index, monkeypatch, HUB, evidence="infra/tests/azure/hub-spoke-platform/evidence-1999-01-01.md")
    _, outcomes, note = release.evidence_for(HUB, index, ROOT_TF)
    assert outcomes == {} and "is missing" in note


def test_a_run_without_result_pass_does_not_count(index, monkeypatch, tmp_path):
    text = (ROOT / "infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md").read_text()
    failed = tmp_path / "evidence-fail.md"  # absolute, so index.root / it is this file
    failed.write_text(text.replace("RESULT: PASS", "RESULT: FAIL"))
    with_proof(index, monkeypatch, HUB, evidence=str(failed))
    _, outcomes, note = release.evidence_for(HUB, index, ROOT_TF)
    assert outcomes == {} and "does not record RESULT: PASS" in note


def test_the_release_reports_its_weakest_must(manifest):
    musts = [r for r in manifest["requirements"] if r["level"] == "must"]
    weakest = min(release.LEVELS.index(r["maturity"]) for r in musts)
    assert manifest["maturity"]["lowest_must"] == weakest
    assert weakest < release.LEVELS.index("offline validated")
