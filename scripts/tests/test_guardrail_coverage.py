import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_guardrail_coverage as module  # noqa: E402

POLICY = "infra/policy-as-code"


def write(root, name, text):
    (root / name).parent.mkdir(parents=True, exist_ok=True)
    (root / name).write_text(text)
    return name


def entry(root, monkeypatch, service="acr"):
    """A correct set of controls for GR-001 of one service."""
    monkeypatch.setattr(module, "ROOT", root)
    package = "package acr.guardrails\n"
    return {
        "checkov": write(root, f"{POLICY}/checkov/{service}/GR_001_x.py", "x = 1\n"),
        "opa": write(root, f"{POLICY}/opa/{service}/GR_001.rego", package),
        "opa_test": write(
            root, f"{POLICY}/opa/{service}/GR_001_test.rego", package + "test_x if true\n"
        ),
        "azure_policy": write(
            root,
            f"{POLICY}/azure-policy/{service}/GR-001-x.json",
            '{"properties": {"metadata": {"guardrail": "GR-001"}, "policyRule": {"if": {}}}}',
        ),
    }


def test_azure_policy_must_be_a_definition_for_the_guardrail(tmp_path, monkeypatch):
    controls = entry(tmp_path, monkeypatch)
    assert module.control_errors("GR-001", controls) == []
    name = controls["azure_policy"]
    for text in (
        "",
        "{}",
        "[]",
        '{"properties": {"metadata": {"guardrail": "GR-002"}, "policyRule": {"if": {}}}}',
        '{"properties": {"metadata": {"guardrail": "GR-001"}}}',
    ):
        write(tmp_path, name, text)
        assert module.control_errors("GR-001", controls), text


def test_opa_test_must_test_the_policy_package(tmp_path, monkeypatch):
    controls = entry(tmp_path, monkeypatch)
    for text in ("", "package acr.guardrails\n", "package vnet.guardrails\ntest_x if true\n"):
        write(tmp_path, controls["opa_test"], text)
        assert module.control_errors("GR-001", controls), text


def test_controls_must_belong_to_the_guardrail_and_engine(tmp_path, monkeypatch):
    controls = entry(tmp_path, monkeypatch)
    for control in ("checkov", "opa", "opa_test", "azure_policy"):
        original = tmp_path / controls[control]
        # The same content filed under another guardrail, then under another engine.
        for wrong in (
            controls[control].replace("001", "002"),
            f"{POLICY}/elsewhere/acr/{original.name}",
        ):
            write(tmp_path, wrong, original.read_text())
            assert module.control_errors("GR-001", {**controls, control: wrong}), wrong


def test_each_module_has_its_own_service_folder():
    def controls(service):
        return {"opa": f"{POLICY}/opa/{service}/GR_001.rego"}

    good = {"a/registry": {"GR-001": controls("acr")}, "b/database": {"GR-001": controls("pg")}}
    assert module.folder_errors(good) == []
    borrowed = {**good, "b/database": {"GR-001": controls("acr")}}
    assert module.folder_errors(borrowed) == ["b/database: acr controls belong to a/registry"]
    mixed = {"a/registry": {"GR-001": controls("acr"), "GR-002": controls("pg")}}
    assert module.folder_errors(mixed) == ["a/registry: controls span acr, pg"]


def test_registry_retains_legacy_admin_files_without_encryption_credit():
    coverage = module.load_yaml(module.ROOT / module.REGISTER)
    legacy = coverage["services"]["containers/container-registry"]["GR-002"]
    assert legacy["status"] == "none"
    assert "checks" not in legacy
    assert "ACR-STD-004" in legacy["gaps"]
    assert all((module.ROOT / legacy[engine]).is_file() for engine in module.CONTROLS)
    assert module.control_errors("GR-002", legacy) == []


def test_each_guardrail_needs_an_actual_implementation_and_a_unique_document():
    entries = {"a/b": {"GR-004": {"status": "none"}}}
    assert module.inventory_errors(entries, ["a/b"], ["GR-004"], ["GR-004"])
    entries["a/b"]["GR-004"]["status"] = "partial"
    assert not module.inventory_errors(entries, ["a/b"], ["GR-004"], ["GR-004"])
    assert module.inventory_errors(entries, ["a/b"], ["GR-004", "GR-004"], ["GR-004"])
    assert module.inventory_errors(entries, ["a/b"], [], ["GR-004"])
    assert module.inventory_errors(entries, [], ["GR-004"], ["GR-004"])


def test_assessment_register_binds_ai_to_existing_standard_ids():
    from check_guardrail_evidence import profile
    ai = profile()["ai"]
    assert not module.ai_errors(ai)
    changed = dict(ai)
    changed["AI-GR-001"] = {"requirements": ["FND-STD-999"]}
    assert module.ai_errors(changed)


def test_control_matrix_has_no_implicit_credit_for_gaps():
    from check_resource_coverage import row_cells
    from repo_docs import schema_errors
    for status in ("none", "not_assessed", "not_implemented", "not_applicable"):
        entry = {"status": status, "scope": "workload", "gaps": "Owner review."}
        data = {"version": 2, "services": {"a/b": {"GR-004": entry}}}
        assert not schema_errors(data, "guardrail-coverage.schema.json", "test")
        cells = row_cells({"module": "infra/terraform/modules/a/b", "name": "Example"}, data, module.ROOT)
        assert cells[5] == "–"
        entry["status"] = "partial"
        assert schema_errors(data, "guardrail-coverage.schema.json", "test")


def test_false_or_incomplete_policy_coverage_fails():
    from repo_docs import schema_errors
    for status in ("implemented", "not_applicable"):
        entry = {"status": status, "gaps": " ", "scope": "resource"}
        data = {"version": 2, "services": {"a/b": {"GR-004": entry}}}
        assert schema_errors(data, "guardrail-coverage.schema.json", "test")


def test_each_module_contributes_once_per_guardrail_in_coverage_table():
    from check_resource_coverage import guardrail_lines
    services = {f"a/{i}": {"GR-004": {"status": status}}
                for i, status in enumerate(("partial", "implemented", "not_assessed", "none"))}
    services["a/extra"] = {}
    assert "| GR-004 | 1 | 1 | 3 |" in guardrail_lines({"services": services})


def test_the_assessment_requires_all_canonical_ids():
    from check_guardrail_evidence import profile
    from repo_docs import schema_errors
    p = profile()
    assert set(p["platform"]) == {f"GR-{n:03d}" for n in range(1, 13)}
    assert set(p["ai"]) == {f"AI-GR-{n:03d}" for n in range(1, 10)}
    ai = dict(p["ai"])
    ai["AI-GR-001\n"] = ai.pop("AI-GR-009")
    assert schema_errors({**p, "ai": ai}, "guardrail-assessment.schema.json", "assessment")
