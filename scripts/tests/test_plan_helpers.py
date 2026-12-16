"""The Log Analytics create plan: a lock whose parent is still unknown, and fixed helper resources."""
import copy
from pathlib import Path
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plan_guard as g  # noqa: E402
import plan_targets  # noqa: E402

SUB = "training"
GROUP = "rg-synthetic"
GROUP_ID = f"/subscriptions/{SUB}/resourceGroups/{GROUP}"
MODULE = "module.law.module.workspace."
WS = MODULE + "azapi_resource.this"
LOCK = MODULE + "azapi_resource.lock[0]"
KEYS = MODULE + "azapi_resource_action.shared_keys"
SLEEP_LOCK = MODULE + "time_sleep.lock_removal[0]"
SLEEP_AMPLS = MODULE + "time_sleep.wait_for_ampls_update"
WS_ID = GROUP_ID + "/providers/Microsoft.OperationalInsights/workspaces/log-synthetic"
LOCK_ID = WS_ID + "/providers/Microsoft.Authorization/locks/lock-CanNotDelete"
WS_TYPE = "Microsoft.OperationalInsights/workspaces@2023-09-01"
LOCK_TYPE = "Microsoft.Authorization/locks@2020-05-01"
AZAPI = "registry.terraform.io/azure/azapi"
TIME = "registry.terraform.io/hashicorp/time"
SELF = ["azapi_resource.this.id", "azapi_resource.this"]


def scope():
    return {
        "service": "log-analytics-workspace", "group": GROUP, "revision": "a" * 40,
        "subscription_sha256": g.sha256(SUB.encode()), "inventory_sha256": "b" * 64, "accepted_gaps": [],
        "expires": 2000000000, "approved_by": "test owner", "change": "example",
        "operations": ["create", "retry", "unlock", "destroy", "destroy-retry", "group-cleanup", "drift-test"],
        "drift_address": WS, "prerequisites": [], "temporary_ids": [WS_ID, LOCK_ID],
        "targets": {
            WS: {"type": "azapi_resource", "arm_type": WS_TYPE, "name": "log-synthetic", "id": WS_ID},
            LOCK: {"type": "azapi_resource", "arm_type": LOCK_TYPE, "name": "lock-CanNotDelete", "id": LOCK_ID},
        },
    }


def resource(address, kind, name, provider, after, unknown, index=None):
    meta = {"address": address, "mode": "managed", "type": kind, "name": name, "provider_name": provider,
            "module_address": MODULE[:-1]}
    if index is not None:
        meta["index"] = index
    return dict(meta, change={"before": None, "after": after, "actions": ["create"], "after_unknown": unknown}), \
        dict(meta, values=after)


def document():
    rows = [
        resource(WS, "azapi_resource", "this", AZAPI,
                 {"name": "log-synthetic", "parent_id": GROUP_ID, "type": WS_TYPE,
                  "body": {"properties": {"retentionInDays": 30}}},
                 {"id": True, "body": {"properties": {"features": {}, "sku": {}}}}),
        resource(LOCK, "azapi_resource", "lock", AZAPI,
                 {"name": "lock-CanNotDelete", "type": LOCK_TYPE,
                  "body": {"properties": {"level": "CanNotDelete"}}},
                 {"id": True, "parent_id": True, "body": {"properties": {}}}, 0),
        resource(KEYS, "azapi_resource_action", "shared_keys", AZAPI,
                 {"action": "sharedKeys", "method": "POST", "type": WS_TYPE, "when": "apply",
                  "sensitive_response_export_values": ["primarySharedKey", "secondarySharedKey"]},
                 {"id": True, "exist": True, "output": True, "resource_id": True, "sensitive_output": True, "response_export_values": [],
                  "sensitive_response_export_values": [False, False]}),
        resource(SLEEP_LOCK, "time_sleep", "lock_removal", TIME, {"destroy_duration": "30s"},
                 {"id": True, "triggers": {"workspace_id": True}}, 0),
        resource(SLEEP_AMPLS, "time_sleep", "wait_for_ampls_update", TIME,
                 {"create_duration": "30s", "destroy_duration": "30s"}, {"id": True}),
    ]
    config = {"resources": [
        {"address": "azapi_resource.this", "mode": "managed", "expressions": {}},
        {"address": "azapi_resource.lock", "mode": "managed", "expressions": {"parent_id": {"references": SELF}}},
        {"address": "azapi_resource_action.shared_keys", "mode": "managed",
         "expressions": {"resource_id": {"references": SELF}}},
    ]}
    return {
        "format_version": "1.2", "terraform_version": "1.17.3", "applyable": True, "complete": True, "errored": False,
        "variables": {"subscription_id": {"value": SUB}},
        "configuration": {"root_module": {"module_calls": {"law": {"module": {"module_calls": {
            "workspace": {"module": config}}}}}}},
        "resource_changes": [c for c, _ in rows],
        "planned_values": {"root_module": {"child_modules": [{"address": "module.law", "child_modules": [
            {"address": "module.law.module.workspace", "resources": [p for _, p in rows]}]}]}},
    }


def changes(plan):
    return {r["address"]: r["change"] for r in plan["resource_changes"]}


def planned(plan):
    return {r["address"]: r for r in plan["planned_values"]["root_module"]["child_modules"][0]
            ["child_modules"][0]["resources"]}


def check(plan, op="create", s=None):
    g.validate_plan(op, plan, s or scope(), {})


def test_create_plan_with_lock_and_fixed_helpers_is_accepted():
    check(document())


def test_known_inputs_skips_only_the_derived_names():
    unknown = {"parent_id": True}
    assert not plan_targets.known_inputs(unknown)
    assert plan_targets.known_inputs(unknown, derived=frozenset({"parent_id"}))
    assert not plan_targets.known_inputs({"parent_id": True, "scope": True}, derived=frozenset({"parent_id"}))


def edit(address, field, value, where="after"):
    def mutate(plan):
        changes(plan)[address][where][field] = value
        if where == "after":
            planned(plan)[address]["values"][field] = value
    return mutate


def edit_unknown(address, value):
    return lambda plan: changes(plan)[address].update(after_unknown=value)


def drop(address):
    def mutate(plan):
        plan["resource_changes"] = [r for r in plan["resource_changes"] if r["address"] != address]
        del planned(plan)[address]
    return mutate


def lock_ref(refs):
    def mutate(plan):
        module = plan["configuration"]["root_module"]["module_calls"]["law"]["module"]["module_calls"]["workspace"]["module"]
        module["resources"][1]["expressions"]["parent_id"]["references"] = refs
    return mutate


def keys_ref(refs):
    def mutate(plan):
        module = plan["configuration"]["root_module"]["module_calls"]["law"]["module"]["module_calls"]["workspace"]["module"]
        module["resources"][2]["expressions"]["resource_id"]["references"] = refs
    return mutate


def action(address, actions):
    return lambda plan: changes(plan)[address].update(actions=actions)


def extra_helper(kind, name, provider, after):
    def mutate(plan):
        change, value = resource(MODULE + f"{kind}.{name}", kind, name, provider, after, {"id": True})
        plan["resource_changes"].append(change)
        planned(plan)  # keep the planned list in step
        plan["planned_values"]["root_module"]["child_modules"][0]["child_modules"][0]["resources"].append(value)
    return mutate


KEYS_UNKNOWN = {"id": True, "exist": True, "output": True, "resource_id": True, "sensitive_output": True,
                "response_export_values": [], "sensitive_response_export_values": [False, False]}


def keys_unknown(**over):
    return edit_unknown(KEYS, dict(KEYS_UNKNOWN, **over))


REFUSED = [
    ("shared_keys id flagged known", keys_unknown(id=False)),
    ("lock parent absent and not unknown", edit_unknown(LOCK, {"id": True, "body": {"properties": {}}})),
    ("lock parent absent and flagged known", edit_unknown(LOCK, {"id": True, "parent_id": False})),
    ("shared_keys resource from another reference", keys_ref(["var.resource_id"])),
    ("shared_keys resource_id both known and unknown", edit(KEYS, "resource_id", WS_ID)),
    ("shared_keys resource_id absent and not unknown",
     edit_unknown(KEYS, {k: v for k, v in KEYS_UNKNOWN.items() if k != "resource_id"})),
    ("shared_keys extra unknown key", keys_unknown(other=True)),
    ("sleep triggers with an extra unknown input",
     edit_unknown(SLEEP_LOCK, {"id": True, "triggers": {"workspace_id": True, "other": True}})),
    ("shared_keys export list unknown", keys_unknown(response_export_values=True)),
    ("lock parent from another reference", lock_ref(["var.parent_id"])),
    ("lock parent from a different resource", lock_ref(["azapi_resource.other.id", "azapi_resource.other"])),
    ("primary has another parent", edit(WS, "parent_id", GROUP_ID + "x")),
    ("primary has another name", edit(WS, "name", "log-other")),
    ("primary has another type", edit(WS, "type", "Microsoft.OperationalInsights/workspaces@2020-08-01")),
    ("primary is only updated", action(WS, ["update"])),
    ("primary is replaced", action(WS, ["delete", "create"])),
    ("lock parent unknown but also listed as a wrong known value", edit(LOCK, "parent_id", GROUP_ID)),
    ("another input on the lock is unknown", edit_unknown(LOCK, {"id": True, "parent_id": True, "scope": True})),
    ("workspace name unknown", edit_unknown(WS, {"id": True, "name": True})),
    ("unlisted helper type", extra_helper("null_resource", "x", "registry.terraform.io/hashicorp/null", {})),
    ("unlisted azapi action", extra_helper("azapi_resource_action", "other", AZAPI,
                                           {"action": "listKeys", "method": "POST", "type": WS_TYPE})),
    ("shared_keys another action", edit(KEYS, "action", "listKeys")),
    ("shared_keys another method", edit(KEYS, "method", "GET")),
    ("shared_keys another type", edit(KEYS, "type", "Microsoft.Storage/storageAccounts@2023-01-01")),
    ("shared_keys with a body", edit(KEYS, "body", {"x": 1})),
    ("shared_keys on another resource", edit(KEYS, "resource_id", WS_ID + "x")),
    ("shared_keys exports another value", edit(KEYS, "sensitive_response_export_values", ["other"])),
    ("shared_keys another provider", lambda p: p["resource_changes"][2].update(provider_name=TIME)),
    ("sleep another duration", edit(SLEEP_AMPLS, "create_duration", "3600s")),
    ("sleep extra input", edit(SLEEP_LOCK, "triggers", {"a": "b"})),
    ("sleep another provider", lambda p: p["resource_changes"][4].update(provider_name=AZAPI)),
    ("helper updated", action(SLEEP_AMPLS, ["update"])),
    ("helper deleted", action(KEYS, ["delete"])),
    ("helper replaced", action(SLEEP_LOCK, ["delete", "create"])),
    ("helper no-op", action(SLEEP_AMPLS, ["no-op"])),
    ("a target is replaced", action(LOCK, ["delete", "create"])),
    ("missing helper", drop(KEYS)),
    ("missing sleep helper", drop(SLEEP_AMPLS)),
]


@pytest.mark.parametrize("label,mutate", REFUSED, ids=[label for label, _ in REFUSED])
def test_refused_before_and_after(label, mutate):
    plan = document()
    mutate(plan)
    with pytest.raises(ValueError) as error:
        check(plan)
    assert str(error.value) in {"unverified scope", "different desired configuration"}


@pytest.mark.parametrize("op", ["retry", "unlock", "destroy", "destroy-retry"])
def test_allowance_is_create_only(op):
    with pytest.raises(ValueError):
        check(document(), op)


def test_helpers_are_refused_for_other_services():
    plan, s = document(), dict(scope(), service="key-vault")
    with pytest.raises(ValueError):
        check(plan, s=s)


def test_unknown_parent_on_a_non_lock_azapi_child_is_refused():
    plan, s = document(), scope()
    child = MODULE + "azapi_resource.child"
    s["targets"][child] = {"type": "azapi_resource", "arm_type": "Microsoft.Insights/diagnosticSettings@2021-05-01-preview",
                           "name": "diag", "id": WS_ID + "/providers/Microsoft.Insights/diagnosticSettings/diag"}
    s["temporary_ids"].append(s["targets"][child]["id"])
    change, value = resource(child, "azapi_resource", "child", AZAPI,
                             {"name": "diag", "type": s["targets"][child]["arm_type"]},
                             {"id": True, "parent_id": True})
    plan["resource_changes"].append(change)
    planned(plan)
    plan["planned_values"]["root_module"]["child_modules"][0]["child_modules"][0]["resources"].append(value)
    with pytest.raises(ValueError):
        check(plan, s=s)


def test_a_resource_outside_the_module_is_refused():
    plan = document()
    other, value = resource("module.other.time_sleep.x", "time_sleep", "x", TIME, {"create_duration": "30s"}, {"id": True})
    plan["resource_changes"].append(other)
    plan["planned_values"]["root_module"].setdefault("resources", []).append(value)
    with pytest.raises(ValueError):
        check(plan)


def test_evaluator_skips_only_named_helpers(tmp_path, monkeypatch):
    plan, s = document(), scope()
    snapshot = tmp_path / "plan.json"
    snapshot.write_bytes(g.canonical(plan))
    monkeypatch.setattr(plan_targets, "policy_contract", lambda service, targets: (tmp_path, [], {"identities": [WS]}, []))
    monkeypatch.setattr(plan_targets, "_opa", lambda *a: None)
    monkeypatch.setattr(plan_targets, "_checkov", lambda *a: [])
    helpers, derived_by_address = g.create_allowances("create", plan, s)
    assert helpers == {KEYS, SLEEP_LOCK, SLEEP_AMPLS} and derived_by_address == {LOCK: frozenset({"parent_id"})}
    plan_targets.evaluate(s["service"], plan, snapshot, s["targets"], "checkov", helpers=helpers, derived_by_address=derived_by_address)
    with pytest.raises(ValueError):
        plan_targets.evaluate(s["service"], plan, snapshot, s["targets"], "checkov", helpers={KEYS}, derived_by_address=derived_by_address)
    with pytest.raises(ValueError):
        plan_targets.evaluate(s["service"], plan, snapshot, s["targets"], "checkov", helpers=helpers)


def test_input_plan_is_not_mutated_by_checks():
    plan = document()
    before = copy.deepcopy(plan)
    check(plan)
    assert plan == before


def test_lock_target_not_named_lock_in_the_module_is_refused():
    plan, s = document(), scope()
    other = MODULE + "azapi_resource.other[0]"
    for row in plan["resource_changes"] + list(planned(plan).values()):
        if row["address"] == LOCK:
            row.update(address=other, name="other")
    s["targets"][other] = s["targets"].pop(LOCK)
    with pytest.raises(ValueError, match="unverified scope"):
        check(plan, s=s)


def test_evaluator_refuses_a_duplicate_helper_address(tmp_path, monkeypatch):
    plan, s = document(), scope()
    plan["resource_changes"].append(copy.deepcopy(plan["resource_changes"][2]))
    snapshot = tmp_path / "plan.json"
    snapshot.write_bytes(g.canonical(plan))
    monkeypatch.setattr(plan_targets, "policy_contract", lambda service, targets: (tmp_path, [], {"identities": [WS]}, []))
    monkeypatch.setattr(plan_targets, "_opa", lambda *a: None)
    monkeypatch.setattr(plan_targets, "_checkov", lambda *a: [])
    helpers, derived_by_address = g.create_allowances("create", document(), s)
    with pytest.raises(ValueError) as error:
        plan_targets.evaluate(s["service"], plan, snapshot, s["targets"], "checkov", helpers=helpers,
                              derived_by_address=derived_by_address)
    assert str(error.value) == "target policy evaluation failed"


def test_plan_without_the_primary_is_refused_with_the_standard_message():
    plan = document()
    drop(WS)(plan)
    with pytest.raises(ValueError) as error:
        check(plan)
    assert str(error.value) == "unverified scope"


def test_plan_without_any_resource_is_refused_with_the_standard_message():
    plan = document()
    plan["resource_changes"], plan["planned_values"]["root_module"] = [], {}
    with pytest.raises(ValueError) as error:
        check(plan)
    assert str(error.value) == "unverified scope"


def test_primary_address_must_end_in_the_exact_resource_name():
    s = scope()
    s["drift_address"] = MODULE + "other_azapi_resource.this"
    s["targets"][s["drift_address"]] = s["targets"].pop(WS)
    with pytest.raises(ValueError) as error:
        g.primary_prefix(s)
    assert str(error.value) == "unverified scope"
    assert g.primary_prefix(scope()) == MODULE


def test_evaluator_refuses_a_helper_address_of_another_type(tmp_path, monkeypatch):
    plan, s = document(), scope()
    plan["resource_changes"][2]["type"] = "azurerm_x"
    snapshot = tmp_path / "plan.json"
    snapshot.write_bytes(g.canonical(plan))
    monkeypatch.setattr(plan_targets, "policy_contract", lambda service, targets: (tmp_path, [], {"identities": [WS]}, []))
    monkeypatch.setattr(plan_targets, "_opa", lambda *a: None)
    monkeypatch.setattr(plan_targets, "_checkov", lambda *a: [])
    helpers, derived_by_address = g.create_allowances("create", document(), s)
    with pytest.raises(ValueError) as error:
        plan_targets.evaluate(s["service"], plan, snapshot, s["targets"], "checkov", helpers=helpers,
                              derived_by_address=derived_by_address)
    assert str(error.value) == "target policy evaluation failed"
