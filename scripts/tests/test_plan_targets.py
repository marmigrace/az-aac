"""Offline policy coverage for saved-plan deployment decisions."""

from copy import deepcopy
import json
from pathlib import Path
import shutil
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import plan_targets as policy  # noqa: E402

ACR = "azurerm_container_registry"
ADDRESS = ACR + ".example"
BASE = {f"CKV_AAC_ACR_00{i}": f"GR-00{i}" for i in range(1, 4)}
EXTRA = {f"CKV_AAC_ACR_STD_00{i}": f"ACR-STD-00{i}" for i in (4, 5)}
ACTIVE = BASE | EXTRA if (policy.OPA / "acr/ACR_STD_004.rego").exists() else BASE
CHECKS = list(ACTIVE)
EXPECTED = sorted(CHECKS + list(ACTIVE.values()))
FIXTURE = ROOT / "infra/policy-as-code/checkov/tests/fixtures/plan-pass.json"


@pytest.fixture
def plan():
    document = json.loads(FIXTURE.read_text())
    document["planned_values"]["root_module"]["resources"][0]["values"]["anonymous_pull_enabled"] = False
    document["resource_changes"][0]["change"]["after"]["anonymous_pull_enabled"] = False
    return document


def make_reports(monkeypatch, mapping):
    value = {"deny": [], "targets": {"registries": [ADDRESS]}}
    if mapping != BASE:
        value["evaluations"] = [{"address": ADDRESS, "id": k, "passed": True} for k in mapping.values()]
    results = {
        "passed_checks": [{"check_id": check, "resource": ADDRESS, "check_result": {"result": "PASSED"}}
                          for check in mapping],
        "failed_checks": [], "skipped_checks": [], "parsing_errors": [],
    }
    checkov = {"check_type": "terraform_plan",
               "summary": {"parsing_errors": 0, "passed": len(mapping), "failed": 0, "skipped": 0},
               "results": results}
    opa = {"result": [{"expressions": [{"value": value}]}]}
    monkeypatch.setattr(policy, "_report", lambda cmd: opa if cmd[0] == "opa" else checkov)
    return value, checkov


@pytest.fixture
def reports(monkeypatch):
    return make_reports(monkeypatch, ACTIVE)


def run(plan, tmp_path):
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(plan))
    targets = {r["address"]: {"type": r["type"]} for r in plan["resource_changes"]}
    return policy.evaluate("container-registry", plan, path, targets, "checkov")


@pytest.mark.skipif(not (shutil.which("opa") and shutil.which("checkov")), reason="needs OPA and Checkov")
def test_real_engines_check_acr(tmp_path, plan):
    assert run(plan, tmp_path) == EXPECTED
    plan["planned_values"]["root_module"]["resources"][0]["values"]["admin_enabled"] = True
    plan["resource_changes"][0]["change"]["after"]["admin_enabled"] = True
    with pytest.raises(ValueError):
        run(plan, tmp_path)


@pytest.mark.parametrize("fault", ["partial", "repeat", "wrong", "empty", "skipped", "failed", "parse",
                                  "undefined", "denial", "missing", "duplicate", "wrong target"])
def test_partial_or_invalid_engine_reports_are_not_evidence(tmp_path, plan, reports, fault):
    assert run(plan, tmp_path) == EXPECTED
    opa, checkov = reports
    results = checkov["results"]
    passed = results["passed_checks"]
    if fault == "partial":
        passed.pop()
    elif fault == "repeat":
        passed[0] = passed[1]
    elif fault == "wrong":
        passed[0]["check_id"] = "CKV_AAC_OTHER_001"
    elif fault == "empty":
        passed.clear()
    elif fault in ("skipped", "failed"):
        results[fault + "_checks"].append(passed[0])
    elif fault == "parse":
        checkov["summary"]["parsing_errors"] = 1
    elif fault == "undefined":
        del opa["deny"]
    elif fault == "denial":
        opa["deny"] = ["denied"]
    elif fault == "missing":
        opa["targets"]["registries"].clear()
    elif fault == "duplicate":
        opa["targets"]["registries"].append(ADDRESS)
    else:
        opa["targets"]["registries"] = [ACR + ".other"]
    with pytest.raises(ValueError):
        run(plan, tmp_path)


@pytest.mark.parametrize("engine", ["opa", "checkov"])
def test_one_checked_target_cannot_conceal_another(plan, reports, tmp_path, engine):
    second = ACR + ".other"
    other = deepcopy(plan["resource_changes"][0])
    other.update(address=second, name="other")
    plan["resource_changes"].append(other)
    item = deepcopy(plan["planned_values"]["root_module"]["resources"][0])
    item.update(address=second, name="other")
    plan["planned_values"]["root_module"]["resources"].append(item)
    opa, checkov = reports
    if engine == "checkov":
        opa["targets"]["registries"].append(second)
        if "evaluations" in opa:
            opa["evaluations"].extend({"address": second, "id": k, "passed": True} for k in ACTIVE.values())
    else:
        checkov["results"]["passed_checks"].extend(
            {"resource": second, "check_id": c, "check_result": {"result": "PASSED"}} for c in CHECKS)
        checkov["summary"]["passed"] += len(CHECKS)
    with pytest.raises(ValueError):
        run(plan, tmp_path)


@pytest.mark.parametrize("flag", [{"admin_enabled": True}, {"tags": {"owner": True}},
                                   {"public_network_access_enabled": 1}, {"tags": None}, None])
def test_unknown_critical_fields_block_even_when_engines_say_pass(tmp_path, plan, reports, flag):
    plan["resource_changes"][0]["change"]["after_unknown"] = flag
    with pytest.raises(ValueError):
        run(plan, tmp_path)


def test_missing_policy_file_blocks(tmp_path, monkeypatch, plan, reports):
    monkeypatch.setattr(policy, "OPA", tmp_path)
    with pytest.raises(ValueError):
        run(plan, tmp_path)


def test_unsupported_or_empty_evaluation_contracts_block():
    for service, targets in [("unknown", {}), ("managed-identity", {}),
                             ("container-registry", {"a": {"type": "azapi_resource",
                                                          "arm_type": "Microsoft.ContainerRegistry/registries@2025-01-01"}}),
                             ("virtual-network", {"nsg": {"type": "azurerm_network_security_group"}})]:
        with pytest.raises(ValueError):
            policy.policy_contract(service, targets)


@pytest.mark.parametrize("service,fixture,collections,pairs", [
    ("managed-identity", "managed-identity/tests/fixtures/plan-pass.json", {"identities"}, 1),
    ("event-hubs", "event-hubs/tests/fixtures/plan-pass.json", {"namespaces", "taggable", "locks"}, 4),
    ("postgresql-flexible-server", "postgresql/tests/fixtures/plan-pass.json", {"servers", "configurations", "taggable"}, 5),
    ("key-vault", "key-vault/tests/fixtures/plan-pass.json", {"vaults", "taggable"}, 3),
    ("log-analytics-workspace", "log-analytics/tests/fixtures/plan-pass.json", {"workspaces"}, 2),
    ("kubernetes-service", "aks/tests/fixtures/plan-avm-pass.json", {"clusters", "pools"}, 6),
    ("virtual-network", "vnet/tests/fixtures/plan-avm-pass.json", {"vnets", "subnets"}, 4),
    ("hub-spoke-platform", "vnet/tests/fixtures/plan-avm-pass.json", {"vnets", "subnets", "peerings"}, 4),
])
@pytest.mark.skipif(not shutil.which("opa"), reason="needs OPA")
def test_real_opa_selectors_across_kits(service, fixture, collections, pairs, tmp_path):
    # Existing policy fixtures exercise the selectors only. Their incomplete
    # inventories and computed fields cannot authorise an apply.
    doc = json.loads((policy.ROOT / "checkov" / fixture).read_text())
    changes = doc["resource_changes"]
    if service == "event-hubs":
        changes.append({"address": "azurerm_eventhub.example", "mode": "managed", "type": "azurerm_eventhub",
                        "change": {"actions": ["create"], "after": {}}})
    if service == "postgresql-flexible-server":
        # The fixture predates the kit's delete lock, which the contract now requires.
        changes.append({"address": "azurerm_management_lock.example", "mode": "managed", "type": "azurerm_management_lock",
                        "change": {"actions": ["create"], "after": {}}})
    if service == "hub-spoke-platform":
        for name in ("hub_to_spoke", "spoke_to_hub"):
            for spoke in ("spoke1", "spoke2"):
                address = f'azurerm_virtual_network_peering.{name}["{spoke}"]'
                changes.append({"address": address, "mode": "managed", "type": "azurerm_virtual_network_peering",
                                "change": {"actions": ["create"], "after_unknown": {}, "after": {
                                    "allow_forwarded_traffic": False, "allow_virtual_network_access": True,
                                    "allow_gateway_transit": False, "use_remote_gateways": False}}})
    path = tmp_path / "selector.json"
    path.write_text(json.dumps(doc))
    targets = {r["address"]: {"type": r["type"], "arm_type": r["change"]["after"].get("type")}
               for r in changes if r["type"] not in ("time_sleep", "azapi_resource_action")}
    directory, policies, selected, checks = policy.policy_contract(service, targets)
    assert set(selected) == collections
    assert len(checks) == pairs
    if service == "event-hubs":
        # The raw create fixture has an unresolved scope. Only the resolved
        # variant can prove this lock belongs to the namespace.
        with pytest.raises(ValueError):
            policy._opa(directory, policies, selected, path)
        namespace, = [r["change"] for r in changes if r["type"] == "azurerm_eventhub_namespace"]
        lock, = [r["change"] for r in changes if r["type"] == "azurerm_management_lock"]
        namespace["after"]["id"] = "/example/namespace"
        lock["after"]["scope"] = namespace["after"]["id"]
        del lock["after_unknown"]["scope"]
        path.write_text(json.dumps(doc))
    policy._opa(directory, policies, selected, path)


def test_identity_needs_its_own_lock_and_both_credentials():
    identity = {"type": "azurerm_user_assigned_identity"}
    lock = {"type": "azurerm_management_lock"}
    fic = {"type": "azurerm_federated_identity_credential"}
    for scope in [[identity], [identity, lock], [identity, fic, fic], [identity, fic, lock]]:
        with pytest.raises(ValueError):
            policy.policy_contract("managed-identity", {str(i): r for i, r in enumerate(scope)})


@pytest.mark.skipif(not (shutil.which("opa") and shutil.which("checkov")), reason="needs OPA and Checkov")
def test_identity_claims_and_lock_match_the_test_kit(tmp_path):
    source = policy.ROOT / "checkov/managed-identity/tests/fixtures/plan-pass.json"
    doc = json.loads(source.read_bytes())
    resources = doc["planned_values"]["root_module"]["child_modules"][0]["resources"]
    credentials = json.loads((ROOT / "infra/tests/azure/managed-identity/managed-identity.tfvars.json")
                             .read_bytes())["federated_credentials"]
    targets = {}
    identity_id = "synthetic-identity"
    path = tmp_path / "identity.json"
    for item, resource in zip(doc["resource_changes"], resources, strict=True):
        assert item["address"] == resource["address"]
        targets[item["address"]] = {"type": item["type"], "id": identity_id}
        change = item["change"]
        if item["type"] == policy.CREDENTIAL:
            index = 0 if item["name"] == "slot_01" else 1
            change["after"].update(credentials[index], parent_id=identity_id, user_assigned_identity_id=identity_id,
                                   resource_group_name="rg-example-test-example-region-001")
            for field in ("parent_id", "user_assigned_identity_id", "resource_group_name"):
                del change["after_unknown"][field]
        if item["type"] == policy.DELETE_LOCK:
            change["after"]["scope"] = identity_id
            del change["after_unknown"]["scope"]
        resource["values"] = change["after"]
    path.write_text(json.dumps(doc))
    assert policy.evaluate("managed-identity", doc, path, targets, "checkov") == ["CKV_AAC_MI_003", "GR-003"]
    resources[1]["values"]["subject"] = "another"
    path.write_text(json.dumps(doc))
    with pytest.raises(ValueError):
        policy.evaluate("managed-identity", doc, path, targets, "checkov")


def test_changed_snapshot_cannot_supply_a_different_pass(tmp_path, reports, plan):
    path = tmp_path / "plan.json"
    path.write_text("{}")
    with pytest.raises(ValueError):
        policy.evaluate("container-registry", plan, path, {ADDRESS: {"type": ACR}}, "checkov")


@pytest.mark.parametrize("value", [True, None, 0])
def test_anonymous_pull_cannot_pass_unchecked(tmp_path, plan, reports, value):
    plan["resource_changes"][0]["change"]["after"]["anonymous_pull_enabled"] = value
    plan["planned_values"]["root_module"]["resources"][0]["values"]["anonymous_pull_enabled"] = value
    with pytest.raises(ValueError):
        run(plan, tmp_path)


@pytest.mark.parametrize("status", [None, {}, {"result": "UNKNOWN"}, {"result": "FAILED"}])
def test_checkov_requires_explicit_pass(tmp_path, plan, reports, status):
    row = reports[1]["results"]["passed_checks"][0]
    if status is None:
        del row["check_result"]
    else:
        row["check_result"] = status
    with pytest.raises(ValueError):
        run(plan, tmp_path)


@pytest.mark.parametrize("counter,bad", [
    ("passed", 2), ("passed", 3.0), ("failed", 1), ("failed", False), ("skipped", 1), ("skipped", None),
])
def test_checkov_summary_must_match_entries(tmp_path, plan, reports, counter, bad):
    summary = reports[1]["summary"]
    if bad is None:
        del summary[counter]
    else:
        summary[counter] = bad
    with pytest.raises(ValueError):
        run(plan, tmp_path)


@pytest.mark.parametrize("field", [
    "resource_group_name", "target_resource_id", "parent", "remote_virtual_network_id",
    "virtual_network_name", "subnet_id", "namespace_name", "log_analytics_workspace_id", "resource_id",
])
def test_unknown_scope_is_a_hold(tmp_path, plan, reports, field):
    flags = plan["resource_changes"][0]["change"]["after_unknown"]
    flags[field] = True
    with pytest.raises(ValueError):
        run(plan, tmp_path)


def test_unknown_markers_must_be_false_at_every_leaf():
    assert policy.known({"body": [{"parent": False}, {}, []], "tags": {}})
    for marker in (True, 0, None, "false"):
        assert not policy.known({"body": [{"parent": False}, {"scope": marker}]})


def acr_profile(tmp_path, monkeypatch, mapping):
    # Model each layout independently so both stay covered after integration.
    declaration = "deny" if mapping == BASE else "results"
    root = tmp_path / "policies"
    for path in ("acr", "opa/acr", "checkov/acr"):
        (root / path).mkdir(parents=True)
    declared = set(mapping) if mapping == BASE else mapping
    (root / "acr/scan_plan.py").write_text(f"CHECKS = {declared!r}")
    for check, rule in mapping.items():
        stem = rule.replace("-", "_")
        (root / "opa/acr" / (stem + ".rego")).write_text(
            f"package acr.guardrails\n{declaration} contains result if {{ # {rule}\n}}")
        (root / "checkov/acr" / (stem + ".py")).write_text(f'check(id="{check}")')
    monkeypatch.setattr(policy, "ROOT", root)
    monkeypatch.setattr(policy, "OPA", root / "opa")
    return make_reports(monkeypatch, mapping)


@pytest.fixture
def extended(tmp_path, monkeypatch):
    return acr_profile(tmp_path, monkeypatch, BASE | EXTRA)


def test_legacy_acr_profile_still_requires_all_three_checks(tmp_path, monkeypatch, plan):
    acr_profile(tmp_path, monkeypatch, BASE)
    assert run(plan, tmp_path) == sorted([*BASE, *BASE.values()])


@pytest.mark.parametrize("fault", ["missing", "repeat", "address", "unknown", "false", "absent", "checkov"])
def test_five_checks_require_every_positive_result(tmp_path, plan, extended, fault):
    assert run(plan, tmp_path) == sorted([*(BASE | EXTRA), *(BASE | EXTRA).values()])
    decision, report = extended
    rows = decision["evaluations"]
    if fault == "missing":
        rows.pop()
    elif fault == "repeat":
        rows[-1] = rows[0]
    elif fault == "address":
        rows[-1]["address"] = ACR + ".other"
    elif fault == "unknown":
        rows[-1]["passed"] = 1
    elif fault == "false":
        rows[-1]["passed"] = False
    elif fault == "absent":
        del decision["evaluations"]
    else:
        report["results"]["passed_checks"].pop()
        report["summary"]["passed"] -= 1
    with pytest.raises(ValueError):
        run(plan, tmp_path)


@pytest.mark.parametrize("fault", ["opa", "checkov", "scanner", "legacy rule", "comment"])
def test_mixed_acr_policy_versions_hold(tmp_path, plan, extended, fault):
    if fault == "scanner":
        (policy.ROOT / "acr/scan_plan.py").write_text(f"CHECKS = {set(BASE)!r}")
    elif fault == "comment":
        (policy.ROOT / "checkov/acr/ACR_STD_005.py").write_text('# id="CKV_AAC_ACR_STD_005"')
    elif fault == "legacy rule":
        (policy.OPA / "acr/GR_002.rego").write_text("package acr.guardrails\ndeny contains msg if { # GR-002\n}")
    else:
        suffix = "rego" if fault == "opa" else "py"
        (policy.ROOT / fault / "acr" / f"ACR_STD_005.{suffix}").unlink()
    with pytest.raises(ValueError):
        run(plan, tmp_path)
