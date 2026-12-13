"""Exercise the actual Checkov loader, decision boundaries and unassigned Azure definitions."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
from checkov.common.models.enums import CheckResult

ROOT = Path(__file__).resolve().parents[2]
IMAGE = "approved.azurecr.io/apps/demo@sha256:" + "a" * 64
FLAG = "express_vulnerability_assessment_enabled"
CHECKS = [
    ("ai-services", "010", "CKV_AAC_AIS_010", "azurerm_cognitive_account", "AIS-STD-005"),
    ("container-apps", "011", "CKV_AAC_CA_011", "azurerm_container_app", "ACR-REQ-016"),
    ("azure-sql", "012", "CKV_AAC_SQL_012", "azurerm_mssql_server", "SQL-STD-007"),
]


def scan(service, conf):
    module = next((ROOT / "checkov" / service / "checks").glob("GR_01*.py"))
    spec = importlib.util.spec_from_file_location(module.stem, module)
    check = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(check)
    return check.check.scan_resource_conf(conf)


def test_ais_std_005_reject_unknown_or_invalid_locations(monkeypatch):
    key = "AAC_ALLOWED_LOCATIONS"
    conf = {"location": ["exampleone"]}
    monkeypatch.delenv(key, raising=False)
    assert scan("ai-services", conf) == CheckResult.FAILED
    for invalid in ("", "not-json", "[]", '"exampleone"', '["exampleone",null]', '["exampleone","*"]'):
        monkeypatch.setenv(key, invalid)
        assert scan("ai-services", conf) == CheckResult.FAILED
    monkeypatch.setenv(key, '["exampleone","exampletwo"]')
    assert scan("ai-services", conf) == CheckResult.PASSED
    for bad in ([None], ["example"], [], ["exampleone", "other"], ["true_after_unknown"]):
        assert scan("ai-services", {"location": bad}) == CheckResult.FAILED


def test_acr_req_016_all_images_must_be_pinned_and_approved(monkeypatch):
    key = "AAC_APPROVED_IMAGES"
    block = {"container": [{"image": [IMAGE]}]}
    conf = {"template": [block]}
    monkeypatch.delenv(key, raising=False)
    assert scan("container-apps", conf) == CheckResult.FAILED
    for invalid in ("garbage", "[]", json.dumps(IMAGE), json.dumps([IMAGE, "tag:latest"])):
        monkeypatch.setenv(key, invalid)
        assert scan("container-apps", conf) == CheckResult.FAILED
    monkeypatch.setenv(key, json.dumps([IMAGE]))
    assert scan("container-apps", conf) == CheckResult.PASSED
    for bad in ([], [{}], [{"container": []}], [block, block], [{**block, "init_container": [{}]}]):
        assert scan("container-apps", {"template": bad}) == CheckResult.FAILED
    for image in (IMAGE[:-1], IMAGE + "f", IMAGE.upper(), IMAGE.replace("demo@", "demo:tag@"), "true_after_unknown"):
        monkeypatch.setenv(key, json.dumps([image]))
        assert scan("container-apps", {"template": [{"container": [{"image": [image]}]}]}) == CheckResult.FAILED


def test_sql_std_007_requires_explicit_true():
    assert scan("azure-sql", {FLAG: [True]}) == CheckResult.PASSED
    for bad in ([False], [1], [None], [True, False], ["true_after_unknown"], ["true"], None):
        assert scan("azure-sql", {FLAG: bad}) == CheckResult.FAILED


@pytest.mark.parametrize("service,number,check_id,resource,requirement", CHECKS)
def test_checkov_scan_and_azure_candidate(tmp_path, service, number, check_id, resource, requirement):
    def app(*images):
        return {"template": [{"container": [{"image": image} if image else {} for image in images]}]}

    fixtures = {
        "010": ({"location": "exampleone"}, {"location": "other"}, {}, {"location": True}),
        "011": (app(IMAGE, IMAGE), app(IMAGE, IMAGE[:-1] + "b"), app(None),
                {"template": [{"container": [{"image": True}]}]}),
        "012": ({FLAG: True}, {FLAG: False}, {}, {FLAG: True}),
    }
    good, bad, absent, unknown = fixtures[number]
    changes, planned = [], []
    for name, values, mask in [("good", good, {}), ("bad", bad, {}), ("unknown", absent, unknown)]:
        identity = {"type": resource, "address": f"{resource}.{name}", "mode": "managed", "name": name,
                    "provider_name": "registry.terraform.io/hashicorp/azurerm"}
        changes.append({**identity, "change": {"actions": ["create"], "before": None,
                                                "after": values, "after_unknown": mask}})
        planned.append({**identity, "values": values})
    plan = {"format_version": "1.2", "terraform_version": "1.17.3", "resource_changes": changes,
            "planned_values": {"root_module": {"resources": planned}}}
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(plan, indent=2))
    run = subprocess.run(
        [sys.executable, "-m", "checkov.main", "-f", str(path), "--framework", "terraform_plan",
         "--external-checks-dir", str(ROOT / "checkov" / service / "checks"),
         "--check", check_id, "--skip-download", "-o", "json"],
        capture_output=True, text=True, timeout=120,
        env={**os.environ, "EVAL_TF_PLAN_AFTER_UNKNOWN": "true", "AAC_ALLOWED_LOCATIONS": '["exampleone"]',
             "AAC_APPROVED_IMAGES": json.dumps([IMAGE])},
    )
    assert run.returncode == 1, run.stderr
    results = json.loads(run.stdout)["results"]
    assert {i["resource"] for i in results["passed_checks"]} == {resource + ".good"}
    assert {i["resource"] for i in results["failed_checks"]} == {resource + ".bad", resource + ".unknown"}
    assert not results["skipped_checks"] and not results["parsing_errors"]

    definition = next((ROOT / "azure-policy" / service).glob(f"GR-{number}-*.json"))
    policy = json.loads(definition.read_text())["properties"]
    assert policy["metadata"]["guardrail"] == "GR-" + number
    assert policy["metadata"]["requirementIds"] == [requirement]
    rule = policy["policyRule"]
    if number == "012":
        assert rule["then"]["effect"] == "AuditIfNotExists"
        assert rule["then"]["details"]["type"] == "Microsoft.Security/assessments"
        assert rule["then"]["details"]["existenceCondition"]["field"] == "id"
    else:
        assert rule["then"] == {"effect": "Audit"}
        param = "allowedLocations" if number == "010" else "approvedImages"
        assert policy["parameters"][param]["type"] == "Array"
        assert "defaultValue" not in policy["parameters"][param]
        assert f"[parameters('{param}')]" in json.dumps(rule["if"])
