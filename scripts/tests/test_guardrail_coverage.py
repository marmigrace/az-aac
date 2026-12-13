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
