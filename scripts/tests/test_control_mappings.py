"""Synthetic changes to the advisory pilot. No provider, network or clock."""
import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_control_mappings as check  # noqa: E402


@pytest.fixture(scope="module")
def inputs():
    return check.read(check.PILOT), check.standards(), check.coverage()


@pytest.fixture
def pilot(inputs):
    return copy.deepcopy(inputs)


def case(data, requirement="ACR-STD-004", aspect="local-admin"):
    return next(row for row in data["mappings"]
                if (row["requirement"], row["aspect"]) == (requirement, aspect))


def test_checked_in_pilot_and_report(inputs):
    data, standards, coverage = inputs
    assert check.errors(*inputs) == []
    report = check.report(data, standards, coverage)
    assert report == check.report(*inputs)
    for word in ("GR-002", "SC-8", "rejected", "partial", "blocked", "AZKVAuditLogs",
                 "ACR-REQ-009", "CKV_AAC_ACR_002", "remaining", "pending-human"):
        assert word in report
    assert "SC-8" not in check.aligns(data, standards)["ACR-STD-004"]
    assert check.aligns(data, standards)["ACR-STD-004"] == [
        "MCSB v1 IM-1", "NIST SP 800-53 Rev. 5 AC-2"]
    assert "NIST SP 800-53 Rev. 5 SC-8" in check.aligns(data, standards)["BLOB-STD-003"]


def test_no_missing_pilot_aspects(inputs):
    data, _, _ = inputs
    network = {"public-access", "endpoint", "dns", "reachability"}
    logs = {"diagnostics", "delivery"}
    expected = {
        "ACR-STD-002": {"endpoint", "reachability"}, "ACR-REQ-012": {"dns"},
        "ACR-STD-003": {"public-access"}, "ACR-STD-004": {"local-admin"},
        "ACR-STD-005": {"anonymous-pull"}, "ACR-STD-006": logs,
        "KV-STD-002": network, "KV-STD-004": {"rbac"}, "KV-STD-005": {"purge"},
        "KV-STD-011": logs, "BLOB-STD-001": network,
        "BLOB-STD-002": {"shared-key", "anonymous-read"},
        "BLOB-STD-003": {"secure-transfer", "tls-floor"},
    }
    for name, aspects in expected.items():
        assert {r["aspect"] for r in data["mappings"] if r["requirement"] == name} == aspects
    for row in data["mappings"]:
        if row["aspect"] in {"dns", "reachability", "purge"}:
            assert all(v["contribution"] == "rejected" for v in row["links"].values())
        if row["aspect"] == "diagnostics":
            assert row["links"]["AU-12"]["contribution"] == "rejected"


@pytest.mark.parametrize("path,value,problem", [
    ("requirement", "ACR-STD-999", "unknown requirement"),
    ("assessment.provider", "azapi", "unsupported provider"),
    ("assessment.resource", "azurerm_storage_account", "unsupported provider"),
    ("assessment.check", "GR-001", "guardrail"),
    ("links.AC-2.rationale", "   ", "rationale"),
    ("links.AC-2.contribution", "full", "contribution"),
    ("links.AC-2.rationale", "Proves full NIST compliance.", "claim"),
    ("links.SC-8.contribution", "partial", "SC-8"),
    ("review", "approved", "review"),
    ("remaining", "", "remaining"),
    ("implementation.path", "infra/terraform/no-such-file.tf", "missing"),
    ("live.status", "compliant", "status"),
])
def test_invalid_aspect(pilot, path, value, problem):
    target = case(pilot[0])
    *keys, last = path.split(".")
    for key in keys:
        target = target[key]
    target[last] = value
    assert problem in "\n".join(check.errors(*pilot))


@pytest.mark.parametrize("defect,problem", [
    ("obsolete", "unknown control"), ("version", "version"), ("rationale", "rationale"),
    ("duplicate", "duplicate aspect"), ("source", "source"), ("coverage", "coverage"),
    ("missing", "missing aspect"), ("contradiction", "claim"),
])
def test_reject_broken_references_and_overclaims(pilot, defect, problem):
    data, standards, coverage = pilot
    row = case(data)
    if defect == "obsolete":
        row["links"]["AC-99"] = row["links"].pop("AC-2")
    elif defect == "version":
        data["frameworks"]["sp"]["version"] = "Rev. 4"
    elif defect == "rationale":
        del row["links"]["AC-2"]["rationale"]
    elif defect == "duplicate":
        data["mappings"].append(dict(row, requirement="ACR-REQ-009"))
    elif defect == "source":
        data["controls"]["AC-2"]["source"] = "https://example.org/obsolete"
    elif defect == "coverage":
        coverage["containers/container-registry"]["GR-002"]["status"] = "none"
    elif defect == "missing":
        data["mappings"].remove(row)
    else:
        row["objective"] = "Azure Policy proves NIST compliance."
    assert problem in "\n".join(check.errors(*pilot))


@pytest.mark.parametrize("version", [1, 2])
def test_alias_and_optional_projection(pilot, version):
    data, standards, coverage = pilot
    row = case(data)
    row["requirement"] = "ACR-REQ-009"
    standard = standards["container-registry"]
    if version == 2:
        rows = standard["musts"] + standard["also_required"]
        standard.clear()
        standard.update(version=2, requirements=rows)
        admin = next(r for r in rows if r["id"] == "ACR-STD-004")
        admin["aligns"] = ["NIST SP 800-53 Rev. 5 AC-2", "MCSB v1 IM-1"]
    assert not check.errors(*pilot)
    if version == 2:
        admin["aligns"].append("NIST SP 800-53 Rev. 5 SC-8")
        assert "aligns" in "\n".join(check.errors(*pilot))
        admin["aligns"] = ["PR.AA-05"]
        assert "aligns" in "\n".join(check.errors(*pilot))


def test_duplicate_yaml_key(tmp_path):
    path = tmp_path / "duplicate.yaml"
    path.write_text("aspect: public\naspect: local\n")
    with pytest.raises(ValueError, match="duplicate"):
        check.read(path)


def test_real_v2_migration_with_alias(pilot):
    data, standards, _ = pilot
    standard = standards["container-registry"]
    rows = []
    for row in standard["musts"] + standard["also_required"]:
        if row["id"] not in check.SCOPE:
            continue
        item = dict(id=row["id"], topic="network", level="must", basis="our-choice",
                    rationale="Synthetic migration", verify="Inspect the property.", waf=row["waf"],
                    statement=row.get("must", row.get("statement")))
        if "replaces" in row:
            item["replaces"] = row["replaces"]
        if item["id"] == "ACR-REQ-012":
            item.update(id="ACR-STD-012", replaces=["ACR-REQ-012"])
        rows.append(item)
    standards["container-registry"] = {
        "resource": "Container Registry", "version": 2, "sources_checked": "2026-12-13",
        "review_by": "2027-06-13", "requirements": rows,
    }
    for item in rows:
        values = check.aligns(data, standards).get(item["id"])
        if values:
            item["aligns"] = values
    assert not check.schema_errors(standards["container-registry"], "resource-standard.schema.json", "v2")
    assert not check.errors(*pilot)
    assert all(check.aligns(data, standards).values())
    assert "ACR-STD-012 / dns" in check.report(*pilot)


@pytest.mark.parametrize("mutation,expected", [
    ("cross-service", "coverage"), ("wrong-id", "guardrail"), ("wrong-rule", "guardrail"),
    ("wrong-record", "record"), ("false-result", "record"), ("wrong-clause", "section"),
    ("wrong-version", "section"), ("wrong-domain", "LT-5"), ("claim", "claim"),
    ("no-rejection", "SC-8"), ("missing-alias", "ambiguous"),
])
def test_evidence_cannot_be_substituted(pilot, mutation, expected):
    data, standards, services = pilot
    acr = services["containers/container-registry"]
    delivery = case(data, "ACR-STD-006", "delivery")["live"]
    if mutation == "cross-service":
        acr["GR-002"] = services["data/blob-storage"]["GR-002"]
    elif mutation == "wrong-id":
        standards["container-registry"]["musts"][3]["checked_by"] = "GR-001"
    elif mutation == "wrong-rule":
        acr["GR-002"]["opa"] = acr["GR-001"]["opa"]
    elif mutation == "wrong-record":
        delivery["record"] = case(data)["live"]["record"]
    elif mutation == "false-result":
        delivery["status"] = "historical"
    elif mutation == "wrong-clause":
        data["controls"]["AC-2"]["section"] = "Chapter 3, AC-2(g)"
    elif mutation == "wrong-version":
        data["controls"]["AC-2"]["section"] = "Rev. 4 AC-2(f)"
    elif mutation == "wrong-domain":
        case(data)["links"]["LT-5"] = case(data)["links"]["AC-2"]
    elif mutation == "claim":
        data["controls"]["AC-2"]["section"] += " proves every NIST control"
    elif mutation == "no-rejection":
        del case(data)["links"]["SC-8"]
    else:
        standards["container-registry"]["musts"][1]["replaces"].append("ACR-REQ-009")
        with pytest.raises(ValueError, match=expected):
            check.errors(*pilot)
        return
    assert expected in "\n".join(check.errors(*pilot))


def test_proposals_are_not_approvals(inputs):
    data = inputs[0]
    registry = check.load_yaml(check.ROOT / "sources/registry.yaml")
    old = copy.deepcopy(registry)
    proposed = check.proposals(data, registry)
    assert old == registry
    assert not {"sources", "candidates"}.intersection(proposed)
    for items in proposed.values():
        for row in items:
            assert set(row) == {"url", "checked_on", "cited_in"}


def test_invalid_input_prints_no_report(pilot, tmp_path, monkeypatch, capsys):
    import yaml

    path = tmp_path / "invalid.yaml"
    case(pilot[0])["links"]["AC-2"]["contribution"] = "full"
    path.write_text(yaml.safe_dump(pilot[0]), encoding="utf-8")
    monkeypatch.setattr(sys, "argv", ["check_control_mappings.py", str(path), "--report"])
    assert check.main() == 1
    out, err = capsys.readouterr()
    assert out == "" and "contribution" in err


def test_many_old_ids_can_share_one_current_requirement(pilot):
    data, standards, _ = pilot
    registry = standards["container-registry"]
    registry["musts"][1]["replaces"].append("ACR-REQ-012")
    registry["also_required"] = [r for r in registry["also_required"] if r["id"] != "ACR-REQ-012"]
    assert not check.errors(*pilot)
    result = check.report(*pilot)
    for aspect in ("dns", "reachability", "endpoint"):
        assert f"ACR-STD-002 / {aspect}" in result


def test_declared_format_must_match_the_standard(pilot):
    pilot[1]["container-registry"]["version"] = 2
    with pytest.raises(ValueError, match="requirements"):
        check.errors(*pilot)


def test_report_overview_is_derived(inputs):
    report = check.report(*inputs)
    assert "24 aspects" in report and "34 partial" in report and "25 rejected" in report
    assert "none (none, none)" not in report
