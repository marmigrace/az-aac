"""Scan both known and unknown planned values. Azure definitions are checked offline."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

CHECKOV = Path(__file__).resolve().parents[1]
KIND = "Microsoft.OperationalInsights/workspaces@2025-07-01"
IMAGE = {
    "publisher": "Canonical",
    "offer": "0001-com-ubuntu-server-jammy",
    "sku": "22_04-lts-gen2",
    "version": "22.04.202501010",
}
SCHEDULE = {"policy_type": "V2", "backup": [{"frequency": "Daily"}], "retention_daily": [{"count": 30}]}
WORKSPACE = {"type": KIND, "body": {"properties": {"retentionInDays": 90}}}


@pytest.mark.parametrize("service,check_id,resource,passing,failing,unknown", [
    ("log-analytics", "CKV_AAC_LAW_007", "azapi_resource",
     [WORKSPACE, *[{"type": KIND, "body": {"properties": {"retentionInDays": n}}} for n in (30, 730)]],
     [{"type": KIND}, {"body": WORKSPACE["body"]}, {**WORKSPACE, "type": KIND.split("@")[0] + "@"},
      *[{"type": KIND, "body": {"properties": {"retentionInDays": n}}} for n in (29, 731, 30.5, "30", True)]],
     ({"type": KIND, "body": {"properties": {}}}, {"body": {"properties": {"retentionInDays": True}}})),
    ("backup", "CKV_AAC_BAK_008", "azurerm_backup_policy_vm",
     [{**SCHEDULE, "retention_daily": [{"count": n}]} for n in (7, 365)],
     [{**SCHEDULE, "policy_type": "V1"}, {**SCHEDULE, "backup": [{"frequency": "Weekly"}]},
      {**SCHEDULE, "backup": []}, {**SCHEDULE, "retention_daily": [{"count": 9}, {"count": 10}]},
      *[{**SCHEDULE, "retention_daily": [{"count": n}]} for n in (6, 366, 7.5, True, "7")]],
     ({**SCHEDULE, "retention_daily": [{}]}, {"retention_daily": [{"count": True}]})),
    ("virtual-machines", "CKV_AAC_VM_009", "azurerm_linux_virtual_machine",
     [{"source_image_reference": [IMAGE]}],
     [{"source_image_reference": []}, {"source_image_reference": [IMAGE, IMAGE]},
      *[{"source_image_reference": [{**IMAGE, **alter}]} for alter in
        ({"version": "latest"}, {"version": "22.04."}, {"version": "22.04.23x"},
         {"version": 123}, {"publisher": "other"}, {"offer": "other"}, {"sku": "other"})]],
     ({"source_image_reference": [{k: v for k, v in IMAGE.items() if k != "version"}]},
      {"source_image_reference": [{"version": True}]})),
])
def test_external_plan_discovery(tmp_path, service, check_id, resource, passing, failing, unknown):
    planned, changes, expected = [], [], {"passed": set(), "failed": set()}
    cases = [("passed", values, {}) for values in passing]
    cases += [("failed", values, {}) for values in [*failing, {}]]
    cases.append(("failed", *unknown))
    for i, (outcome, values, markers) in enumerate(cases):
        address = f"{resource}.case{i}"
        provider = "azure/azapi" if resource == "azapi_resource" else "hashicorp/azurerm"
        row = {"address": address, "name": f"case{i}", "type": resource, "mode": "managed",
               "provider_name": "registry.terraform.io/" + provider}
        expected[outcome].add(address)
        planned.append({**row, "values": values})
        changes.append({**row, "change": {"actions": ["create"], "before": None,
                                          "after": values, "after_unknown": markers}})
    plan = tmp_path / "plan.json"
    plan.write_text(json.dumps({"format_version": "1.2", "terraform_version": "1.17.3",
                                "planned_values": {"root_module": {"resources": planned}},
                                "resource_changes": changes}, indent=2), encoding="utf-8")
    for mode in ("", "true"):
        run = subprocess.run(
            [sys.executable, "-m", "checkov.main", "-f", str(plan), "--framework", "terraform_plan",
             "--external-checks-dir", str(CHECKOV / service / "checks"), "--check", check_id,
             "--skip-download", "-o", "json"],
            capture_output=True, text=True, env={**os.environ, "EVAL_TF_PLAN_AFTER_UNKNOWN": mode}, timeout=90,
        )
        assert run.returncode == 1, run.stderr
        results = json.loads(run.stdout)["results"]
        for outcome, addresses in expected.items():
            rows = results[outcome + "_checks"]
            assert {r["resource"] for r in rows if r["check_id"] == check_id} == addresses


@pytest.mark.parametrize("name,requirement,kind,field", [
    ("log-analytics/GR-007-log-analytics-retention", "LAW-STD-017",
     "Microsoft.OperationalInsights/workspaces", "retentionInDays"),
    ("backup/GR-008-vm-schedule", "BAK-STD-008",
     "Microsoft.RecoveryServices/vaults/backupPolicies", "backupManagementType"),
    ("virtual-machines/GR-009-approved-image", "VM-STD-014",
     "Microsoft.Compute/virtualMachines", "storageProfile.imageReference.version"),
])
def test_audit_scope(name, requirement, kind, field):
    path = CHECKOV.parent / "azure-policy" / (name + ".json")
    policy = json.loads(path.read_text(encoding="utf-8"))["properties"]
    assert policy["metadata"]["guardrail"] == path.name[:6]
    ids = ["BAK-STD-008", "BAK-STD-009"] if requirement == "BAK-STD-008" else [requirement]
    assert policy["metadata"]["requirementIds"] == ids
    assert policy["metadata"]["aliasStatus"] == "unverified"
    assert policy["mode"] == "All"
    effect = policy["parameters"]["effect"]
    assert effect["allowedValues"] == ["Audit"] and effect["defaultValue"] == "Audit"
    assert policy["policyRule"]["then"] == {"effect": "[parameters('effect')]"}
    conditions = policy["policyRule"]["if"]["allOf"]
    assert conditions[0] == {"field": "type", "equals": kind}
    alias = kind + "/" + field
    if requirement == "LAW-STD-017":
        assert conditions[1]["anyOf"] == [{"field": alias, "exists": "false"},
                                           {"field": alias, "less": 30}, {"field": alias, "greater": 730}]
    elif requirement == "BAK-STD-008":
        assert conditions[1] == {"field": alias, "equals": "AzureIaasVM"}
        frequency = kind + "/AzureIaasVM.schedulePolicy.SimpleSchedulePolicyV2.scheduleRunFrequency"
        duration = kind + "/AzureIaasVM.retentionPolicy.LongTermRetentionPolicy.dailySchedule.retentionDuration."
        assert conditions[2]["anyOf"] == [
            {"field": frequency, "notEquals": "Daily"}, {"field": duration + "durationType", "notEquals": "Days"},
            {"field": duration + "count", "exists": "false"}, {"field": duration + "count", "less": 7},
            {"field": duration + "count", "greater": 365},
        ]
    else:
        assert "defaultValue" not in policy["parameters"]["approvedVersions"]
        checks = conditions[1]["anyOf"]
        assert {"field": alias, "notIn": "[parameters('approvedVersions')]"} in checks
        assert {"field": alias, "notLike": "22.04.*"} in checks
        for key in ("publisher", "offer", "sku"):
            assert {"field": kind + "/storageProfile.imageReference." + key,
                    "notEquals": IMAGE[key]} in checks
