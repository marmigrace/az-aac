"""Require each identity control to inspect a matching resource, including explicit unknowns."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest
from checkov.common.models.enums import CheckResult

BASE = Path(__file__).resolve().parents[2]
VAULT = "Microsoft.KeyVault/vaults"
CASES = [
    ("ai-search", "SEA_004", "azurerm_search_service", "Microsoft.Search/searchServices",
     {"local_authentication_enabled": "disableLocalAuth"}),
    ("microsoft-foundry", "FND_004", "azurerm_cognitive_account", "Microsoft.CognitiveServices/accounts",
     {"local_auth_enabled": "disableLocalAuth"}),
    ("event-hubs", "EH_004", "azurerm_eventhub_namespace", "Microsoft.EventHub/namespaces",
     {"local_authentication_enabled": "disableLocalAuth"}),
    ("service-bus", "SB_004", "azurerm_servicebus_namespace", "Microsoft.ServiceBus/namespaces",
     {"local_auth_enabled": "disableLocalAuth"}),
    ("blob-storage", "BLOB_004", "azurerm_storage_account", "Microsoft.Storage/storageAccounts",
     {"shared_access_key_enabled": "allowSharedKeyAccess", "allow_nested_items_to_be_public": "allowBlobPublicAccess"}),
    ("key-vault", "KV_005", "azapi_resource", VAULT, {"enableRbacAuthorization": "enableRbacAuthorization"}),
    ("key-vault", "KV_006", "azapi_resource", VAULT, {"enablePurgeProtection": "enablePurgeProtection"}),
]


def fields(arm, values, unknown=False):
    if arm == VAULT:
        fields = {"body": {"properties": values}}
        if not unknown:
            fields["type"] = VAULT + "@2026-02-01"
        return fields
    if arm == "Microsoft.CognitiveServices/accounts" and not unknown:
        return {"kind": "AIServices", **values}
    return values


def check_fields(arm, values):
    conf = fields(arm, values)
    if "kind" in conf:
        conf["kind"] = [conf["kind"]]
    return conf


@pytest.mark.parametrize("service,code,kind,arm,flags", CASES)
def test_identity_check_and_audit_definition(service, code, kind, arm, flags):
    guardrail = "GR-" + code[-3:]
    directory = BASE / "checkov" / service / "checks"
    source, = directory.glob(guardrail.replace("-", "_") + "_*.py")
    spec = importlib.util.spec_from_file_location(code, source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    check = module.check
    assert check.id == "CKV_AAC_" + code
    good = {k: arm == VAULT for k in flags}
    valid = check_fields(arm, {k: [v] for k, v in good.items()})
    assert check.scan_resource_conf(valid) == CheckResult.PASSED
    for key in flags:
        for value in (None, [], [None], [int(good[key])], [not good[key]], [good[key], good[key]],
                      ["true_after_unknown"], [str(good[key]).lower()]):
            values = {k: [v] for k, v in good.items()}
            if value is None:
                del values[key]
            else:
                values[key] = value
            assert check.scan_resource_conf(check_fields(arm, values)) == CheckResult.FAILED
    if arm == VAULT:
        for conf in ({}, {"type": ["${var.type}"]}, {"type": [VAULT + "@2026-02-01"], "body": ["true_after_unknown"]}):
            assert check.scan_resource_conf(conf) == CheckResult.FAILED
        assert check.scan_resource_conf({"type": [VAULT + "/secrets@2026-02-01"]}) == CheckResult.UNKNOWN
    if service == "microsoft-foundry":
        assert check.scan_resource_conf({"kind": ["OpenAI"]}) == CheckResult.UNKNOWN
        assert check.scan_resource_conf({"kind": ["true_after_unknown"], "local_auth_enabled": [False]}) == CheckResult.FAILED

    azure, = (BASE / "azure-policy" / service).glob(guardrail + "-*.json")
    props = json.loads(azure.read_text())["properties"]
    assert props["metadata"]["guardrail"] == guardrail
    predicates = [{"field": "type", "equals": arm}]
    if service == "microsoft-foundry":
        predicates.append({"field": "kind", "equals": "AIServices"})
    tests = [{"field": f"{arm}/{a}", "notEquals": service != "blob-storage"} for a in flags.values()]
    predicates.append(tests[0] if len(tests) == 1 else {"anyOf": tests})
    assert props["policyRule"] == {"if": {"allOf": predicates}, "then": {"effect": "Audit"}}


@pytest.mark.parametrize("service,code,kind,arm,flags", CASES)
def test_identity_plan_cli(tmp_path, service, code, kind, arm, flags):
    good = {key: arm == VAULT for key in flags}
    cases = {"valid": (good, {})}
    for key in flags:
        cases["bad_" + key] = ({**good, key: not good[key]}, {})
        cases["unknown_" + key] = ({k: v for k, v in good.items() if k != key}, {key: True})
    planned, changes = [], []
    for name, (data, unknown) in cases.items():
        item = {"address": f"{kind}.{name}", "name": name, "type": kind, "mode": "managed", "provider_name": "synthetic"}
        after = fields(arm, data)
        planned.append({**item, "values": after})
        changes.append({**item, "change": {"actions": ["create"], "before": None, "after": after,
                                           "after_unknown": fields(arm, unknown, unknown=True)}})
    plan = {"format_version": "1.2", "terraform_version": "1.17.3", "resource_changes": changes,
            "planned_values": {"root_module": {"resources": planned}}}
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(plan, indent=2))
    result = subprocess.run(
        [sys.executable, "-m", "checkov.main", "-f", str(path), "--framework", "terraform_plan",
         "--external-checks-dir", str(BASE / "checkov" / service / "checks"), "--check", "CKV_AAC_" + code,
         "--skip-download", "-o", "json"], capture_output=True, text=True,
        env={**os.environ, "EVAL_TF_PLAN_AFTER_UNKNOWN": "true"},
    )
    assert result.returncode == 1, result.stderr
    report = json.loads(result.stdout)["results"]
    assert [r["resource"] for r in report["passed_checks"]] == [kind + ".valid"]
    assert sorted(r["resource"] for r in report["failed_checks"]) == sorted(
        kind + "." + name for name in cases if name != "valid"
    )
