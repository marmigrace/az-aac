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


def rows_of(standard):
    """Requirement rows of either standard format, so tests do not depend on position."""
    if standard.get("version") == 2:
        return standard["requirements"]
    return standard["musts"] + standard.get("also_required", [])


def row_of(standard, identifier):
    return next(r for r in rows_of(standard) if r["id"] == identifier)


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
        coverage["containers/container-registry"]["GR-002"]["status"] = "partial"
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
    if version == 1 and standard.get("version") == 2:
        # No live version 1 registry remains, so give the same rows the version 1 shape.
        rows = rows_of(standard)
        for r in rows:
            r.pop("aligns", None)
        standard.clear()
        standard.update(version=1, musts=rows)
    if version == 2:
        rows = rows_of(standard)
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
    for row in rows_of(standard):
        if row["id"] not in check.SCOPE:
            continue
        item = dict(id=row["id"], topic="network", level="must", basis="our-choice",
                    rationale="Synthetic migration", verify="Inspect the property.", waf=row["waf"],
                    statement=row.get("must", row.get("statement")))
        if row.get("checked_by"):
            item["checked_by"] = row["checked_by"]
        if "proven_by" in row:
            item["proven_by"] = row["proven_by"]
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
        row_of(standards["container-registry"], "ACR-STD-004")["checked_by"] = "GR-001"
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
        row_of(standards["container-registry"], "ACR-STD-002")["replaces"].append("ACR-REQ-009")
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
    row_of(registry, "ACR-STD-002")["replaces"].append("ACR-REQ-012")
    key = "requirements" if registry.get("version") == 2 else "also_required"
    registry[key] = [r for r in registry[key] if r["id"] != "ACR-REQ-012"]
    assert not check.errors(*pilot)
    result = check.report(*pilot)
    for aspect in ("dns", "reachability", "endpoint"):
        assert f"ACR-STD-002 / {aspect}" in result


def test_declared_format_must_match_the_standard(pilot):
    standard = pilot[1]["container-registry"]
    other = 1 if standard["version"] == 2 else 2
    standard["version"] = other
    with pytest.raises(ValueError, match="requirements" if other == 2 else "musts"):
        check.errors(*pilot)


def test_report_overview_is_derived(inputs):
    report = check.report(*inputs)
    assert "24 aspects" in report and "34 partial" in report and "25 rejected" in report
    assert "none (none, none)" not in report


@pytest.mark.parametrize("key,aspect,suffix", [
    ("ACR-STD-004", "local-admin", "admin"),
    ("ACR-STD-005", "anonymous-pull", "anonymous-pull"),
])
def test_registry_identity_has_separate_policy_and_mock(inputs, key, aspect, suffix):
    data, standards, coverage = inputs
    row = case(data, key, aspect)
    assert row["assessment"]["method"] == "requirement"
    assert row["assessment"]["check"] == key
    assert row["assessment"]["proof"].endswith("containers/container-registry/tests/baseline.tftest.hcl")
    assert row["live"]["status"] == "historical"
    assert coverage["containers/container-registry"]["GR-002"]["status"] == "none"
    section = check.report(*inputs).split(f"## {key} / {aspect}")[1].split("## ")[0]
    stem = key.replace("-", "_")
    for expected in [f"CKV_AAC_{stem}", f"checkov/acr/{stem}.py", f"opa/acr/{stem}.rego",
                     f"opa/acr/{stem}_test.rego", f"azure-policy-requirements/acr/{key}-{suffix}.json"]:
        assert expected in section
    assert ("CKV_AAC_ACR_002" in section) == (aspect == "local-admin")
    assert ("GR_002_acr_admin.py" in section) == (aspect == "local-admin")
    assert all("SC-8" not in link for link in check.aligns(data, standards)[key])


@pytest.mark.parametrize("key", ["ACR-STD-004", "ACR-STD-005"])
@pytest.mark.parametrize("defect", ["other-id", "guardrail", "wrong-mock", "checkov", "opa", "opa_test", "azure"])
def test_registry_identity_rejects_incomplete_or_crossed_bindings(pilot, key, defect):
    data, standards, _ = pilot
    identity = next(r for r in check.requirements(standards["container-registry"]) if r["id"] == key)
    assessment = next(row["assessment"] for row in data["mappings"] if row["requirement"] == key)
    if defect == "other-id":
        assessment["check"] = "ACR-STD-005" if key == "ACR-STD-004" else "ACR-STD-004"
    elif defect == "guardrail":
        identity["checked_by"] = "GR-002"
    elif defect == "wrong-mock":
        assessment["proof"] = "infra/terraform/modules/data/blob-storage/tests/baseline.tftest.hcl"
    else:
        stem = key.replace("-", "_")
        pattern = {"checkov": f"/{stem}.py", "opa": f"/{stem}.rego",
                   "opa_test": f"/{stem}_test.rego", "azure": f"/{key}-"}[defect]
        identity["proven_by"] = [p for p in identity["proven_by"] if pattern not in p]
    assert any(key in error for error in check.errors(*pilot))


def test_registry_identity_cannot_drop_parallel_admin_check(pilot):
    pilot[2]["containers/container-registry"]["GR-002"].pop("opa_test")
    assert any("ACR-STD-004" in error and "coverage" in error for error in check.errors(*pilot))


def test_registry_public_access_cannot_lose_guardrail(pilot):
    row_of(pilot[1]["container-registry"], "ACR-STD-003").pop("checked_by", None)
    assert any("ACR-STD-003" in error and "GR-001" in error for error in check.errors(*pilot))


@pytest.mark.parametrize("engine", ["checkov", "opa", "opa_test", "azure_policy"])
def test_registry_rule_must_name_the_exact_requirement(inputs, monkeypatch, engine):
    key = "ACR-STD-005"
    path = check.ROOT / check.identity_files(key)[engine]
    marker = "CKV_AAC_ACR_STD_005" if engine == "checkov" else key
    read_text = Path.read_text

    def substitute(file, *args, **kwargs):
        text = read_text(file, *args, **kwargs)
        return text.replace(marker, marker + "0") if file == path else text

    monkeypatch.setattr(Path, "read_text", substitute)
    assert any(key in error and path.name in error for error in check.errors(*inputs))
