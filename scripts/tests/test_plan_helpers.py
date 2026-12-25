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


ALL_HELPERS = {KEYS, SLEEP_LOCK, SLEEP_AMPLS}
CLOUD = {WS: WS_ID, LOCK: LOCK_ID}


def applied():
    """The create plan's resources as Terraform state holds them after apply."""
    rows = {a: copy.deepcopy(r) for a, r in planned(document()).items()}
    values = {a: r["values"] for a, r in rows.items()}
    values[WS]["id"] = WS_ID
    values[LOCK].update(id=LOCK_ID, parent_id=WS_ID)
    values[KEYS].update(id=WS_ID, resource_id=WS_ID, response_export_values=[], body=None, output={})
    values[SLEEP_LOCK].update(id="2026-01-01T00:00:00Z", triggers={"workspace_id": WS_ID}, create_duration=None)
    values[SLEEP_AMPLS].update(id="2026-01-01T00:00:01Z", triggers=None)
    return rows


def use_state(monkeypatch, rows):
    root = {"child_modules": [{"address": "module.law", "child_modules": [
        {"address": "module.law.module.workspace", "resources": list(rows.values())}]}]}
    monkeypatch.setattr(g, "run", lambda *args: g.canonical({"values": {"root_module": root}}))


def later(op, survivors=None):
    """A saved plan of a later operation over the surviving state."""
    rows = {a: r for a, r in applied().items() if survivors is None or a in survivors}
    resources, result = [], []
    for address, row in rows.items():
        gone = op.startswith("destroy") or (op == "unlock" and address in (LOCK, SLEEP_LOCK))
        before = row["values"]
        after = None if gone else copy.deepcopy(before)
        action_ = "delete" if gone else "no-op"
        if op == "repair" and address == WS:
            action_ = "update"
            before = copy.deepcopy(before)
            before["body"]["properties"]["features"] = {"disableLocalAuth": False}
            after["body"]["properties"]["features"] = {"disableLocalAuth": True}
        meta = {k: v for k, v in row.items() if k != "values"}
        result.append(dict(meta, change={"before": before, "after": after, "actions": [action_], "after_unknown": {}}))
        if after:
            resources.append(dict(meta, values=after))
    plan = document()
    plan["resource_changes"] = result
    plan["planned_values"]["root_module"]["child_modules"][0]["child_modules"][0]["resources"] = resources
    owned = {a: i for a, i in CLOUD.items() if a in rows}
    return plan, owned, ALL_HELPERS & rows.keys()


def original_plan():
    plan = document()
    values = {a: r["values"] for a, r in planned(plan).items()}
    values[WS]["body"]["properties"]["features"] = {"disableLocalAuth": True}
    values[LOCK]["parent_id"] = WS_ID
    return plan


def check_later(op, plan, owned, held, initial=None):
    s = dict(scope(), operations=scope()["operations"] + ["repair"])
    initial = initial or original_plan()
    initial["variables"]["lock"] = {"value": {"kind": "CanNotDelete"}}
    plan["variables"]["lock"] = {"value": None} if op == "unlock" else initial["variables"]["lock"]
    if op != "repair":
        # Only the repair plan changes the workspace, so other plans keep the original body.
        planned(initial)[WS]["values"]["body"]["properties"].pop("features")
    g.validate_plan(op, plan, s, owned, initial, held)


def test_state_with_the_fixed_helpers_matches_the_signed_targets(monkeypatch):
    use_state(monkeypatch, applied())
    assert g.owned_state(Path("synthetic"), scope()) == (CLOUD, ALL_HELPERS)


def test_other_services_get_no_state_allowance(monkeypatch):
    use_state(monkeypatch, applied())
    owned, held = g.owned_state(Path("synthetic"), dict(scope(), service="key-vault"))
    assert not held and ALL_HELPERS <= owned.keys()


@pytest.mark.parametrize("kind,name,provider", [
    ("azapi_resource", "extra", AZAPI), ("azapi_resource_action", "other", AZAPI), ("time_sleep", "extra", TIME),
])
def test_an_unsigned_resource_in_state_stays_in_the_owned_set(monkeypatch, kind, name, provider):
    rows, address = applied(), MODULE + f"{kind}.{name}"
    rows[address] = resource(address, kind, name, provider, {"id": "x"}, {})[1]
    use_state(monkeypatch, rows)
    owned, held = g.owned_state(Path("synthetic"), scope())
    assert address in owned and address not in held


BAD_HELPERS = [
    (KEYS, "action", "regenerateSharedKey"), (KEYS, "method", "DELETE"), (KEYS, "when", "destroy"),
    (KEYS, "resource_id", WS_ID + "x"), (KEYS, "type", LOCK_TYPE), (KEYS, "body", {"x": 1}),
    (KEYS, "response_export_values", ["*"]), (KEYS, "headers", {"a": "b"}),
    (SLEEP_LOCK, "triggers", {"workspace_id": WS_ID + "x"}), (SLEEP_LOCK, "destroy_duration", "1h"),
    (SLEEP_AMPLS, "triggers", {"a": "b"}),
]


@pytest.mark.parametrize("address,field,value", BAD_HELPERS)
def test_a_changed_helper_is_refused_in_state_and_in_cleanup(monkeypatch, address, field, value):
    rows = applied()
    rows[address]["values"][field] = value
    use_state(monkeypatch, rows)
    with pytest.raises(ValueError):
        g.owned_state(Path("synthetic"), scope())
    plan, owned, held = later("destroy")
    changes(plan)[address]["before"][field] = value
    with pytest.raises(ValueError):
        check_later("destroy", plan, owned, held)


@pytest.mark.parametrize("field,value", [("type", "null_resource"), ("provider_name", "registry.terraform.io/x/y")])
def test_a_helper_of_another_type_or_provider_is_refused_in_state(monkeypatch, field, value):
    rows = applied()
    rows[KEYS][field] = value
    use_state(monkeypatch, rows)
    with pytest.raises(ValueError):
        g.owned_state(Path("synthetic"), scope())


@pytest.mark.parametrize("op", ["repair", "unlock", "destroy", "destroy-retry"])
def test_later_operations_accept_the_verified_helpers(op):
    check_later(op, *later(op))


@pytest.mark.parametrize("survivors", [{SLEEP_AMPLS}, {WS, SLEEP_AMPLS}, {WS, KEYS}])
def test_cleanup_can_finish_from_partial_state(survivors):
    check_later("destroy-retry", *later("destroy-retry", survivors))


@pytest.mark.parametrize("fault", ["not in state", "not in the original plan", "unsigned", "replaced", "missing"])
def test_later_plan_helpers_must_match_state_and_the_original_plan(fault):
    plan, owned, held = later("destroy")
    initial = original_plan()
    if fault == "not in state":
        held = held - {KEYS}
    elif fault == "not in the original plan":
        rows = initial["planned_values"]["root_module"]["child_modules"][0]["child_modules"][0]["resources"]
        rows[:] = [r for r in rows if r["address"] != KEYS]
    elif fault == "unsigned":
        extra = copy.deepcopy(plan["resource_changes"][-1])
        extra.update(address=MODULE + "time_sleep.extra", name="extra")
        plan["resource_changes"].append(extra)
    elif fault == "replaced":
        changes(plan)[KEYS]["actions"] = ["delete", "create"]
    else:
        plan["resource_changes"] = [r for r in plan["resource_changes"] if r["address"] != KEYS]
    with pytest.raises(ValueError):
        check_later("destroy", plan, owned, held, initial)


@pytest.mark.parametrize("op", ["destroy", "destroy-retry"])
@pytest.mark.parametrize("survivors", [{WS}, {WS, LOCK}], ids=["ws", "ws-lock"])
def test_cleanup_can_finish_when_no_helper_is_left(op, survivors):
    check_later(op, *later(op, survivors))


def test_a_lock_without_its_workspace_still_holds():
    # Terraform removes the lock first, so this state is not expected. The lock delete rule needs the workspace.
    with pytest.raises(ValueError):
        check_later("destroy-retry", *later("destroy-retry", {LOCK}))


def test_retry_with_helpers_still_holds():
    with pytest.raises(ValueError):
        check_later("retry", *later("retry"))


@pytest.mark.parametrize("fault", [None, "missing helper", "unsigned", "changed helper"])
def test_before_proof_decision_with_helper_resources_in_state(tmp_path, monkeypatch, fault):
    rows, work = applied(), tmp_path.resolve()
    work.chmod(0o700)
    if fault == "missing helper":
        del rows[KEYS]
    elif fault == "unsigned":
        address = MODULE + "azapi_resource.extra"
        rows[address] = resource(address, "azapi_resource", "extra", AZAPI, {"id": WS_ID + "x"}, {})[1]
    elif fault == "changed helper":
        rows[KEYS]["values"]["resource_id"] = WS_ID + "x"
    root = {"child_modules": [{"address": "module.law", "child_modules": [
        {"address": "module.law.module.workspace", "resources": list(rows.values())}]}]}

    def read(*args):
        if args[:3] == ("az", "account", "show"):
            return SUB.encode()
        if args[0] == "terraform":
            return g.canonical({"values": {"root_module": root}})
        if args[:3] == ("az", "resource", "list"):
            return g.canonical([WS_ID])
        assert args[:3] == ("az", "lock", "list")
        return g.canonical([{"id": LOCK_ID, "level": "CanNotDelete"}])

    monkeypatch.delenv("ARM_SUBSCRIPTION_ID", raising=False)
    monkeypatch.setenv("TF_VAR_subscription_id", SUB)
    monkeypatch.setattr(g, "run", read)
    monkeypatch.setattr(g, "revision", lambda: "a" * 40)
    monkeypatch.setattr(g, "authority", lambda *a: scope())
    monkeypatch.setattr(g, "baseline", lambda *a: "base")
    monkeypatch.setattr(g, "runtime", lambda *a: "prepared")
    monkeypatch.setattr(g, "file_hash", lambda path: "original")
    args = ["before-proof", "log-analytics-workspace", str(work), str(work / "terraform/root"), GROUP,
            "checkov", "base", "prepared", "original", "0", ""]
    if fault is None:
        assert g.decide(args, [SUB, ""], {}) == "base"
    else:
        with pytest.raises(ValueError):
            g.decide(args, [SUB, ""], {})


def repair_case():
    """A saved create plan, then the repair plan after the drift: the lock now shows its parent and an empty output."""
    initial = document()
    ws_body = {"properties": {"retentionInDays": 30, "features": {"disableLocalAuth": True}}}
    changes(initial)[WS]["after"]["body"] = ws_body
    planned(initial)[WS]["values"]["body"] = copy.deepcopy(ws_body)
    plan, s = document(), scope()
    s["operations"].append("repair")
    owned = {WS: WS_ID, LOCK: LOCK_ID}
    plan["resource_changes"] = []
    resources = []
    for row in initial["resource_changes"]:
        address, change = row["address"], row["change"]
        values = copy.deepcopy(change["after"])
        if address == WS:
            values.update(id=WS_ID)
            before = copy.deepcopy(values)
            before["body"]["properties"]["features"]["disableLocalAuth"] = False
            new = dict(actions=["update"], before=before, after=values, after_unknown={})
        elif address == LOCK:
            values.update(id=LOCK_ID, parent_id=WS_ID, output={})
            new = dict(actions=["no-op"], before=copy.deepcopy(values), after=values, after_unknown={})
        else:
            values.update(id="helper")
            if address == KEYS:
                values.update(resource_id=WS_ID, sensitive_response_export_values=["primarySharedKey", "secondarySharedKey"])
            if address == SLEEP_LOCK:
                values.update(triggers={"workspace_id": WS_ID})
            new = dict(actions=["no-op"], before=copy.deepcopy(values), after=values, after_unknown={})
        plan["resource_changes"].append(dict(row, change=new))
        resources.append({k: v for k, v in row.items() if k != "change"} | {"values": copy.deepcopy(new["after"])})
    plan["planned_values"]["root_module"]["child_modules"][0]["child_modules"][0]["resources"] = resources
    return initial, plan, s, owned


def repair(initial, plan, s, owned):
    g.validate_plan("repair", plan, s, owned, initial, frozenset(g.helper_set(s)))


def test_repair_plan_with_an_assigned_lock_parent_is_accepted():
    repair(*repair_case())


def recomputed_output_case():
    """The real repair plan: the update makes the workspace output unknown and drops it from the planned values."""
    initial, plan, s, owned = repair_case()
    change = changes(plan)[WS]
    change["before"]["output"] = {"example": "value"}
    change["after_unknown"] = {"output": True}
    return initial, plan, s, owned, change


def test_repair_plan_with_a_recomputed_workspace_output_is_accepted():
    initial, plan, s, owned, change = recomputed_output_case()
    planned_ws = [r for r in plan["planned_values"]["root_module"]["child_modules"][0]["child_modules"][0]["resources"]
                  if r["address"] == WS][0]
    assert "output" not in change["after"] and "output" not in planned_ws["values"]
    repair(initial, plan, s, owned)


@pytest.mark.parametrize("name", [
    "another field is unknown", "output is kept but unknown", "the unknown output hides a changed field",
    "the drift is not reversed"])
def test_repair_still_refuses_unsafe_output_changes(name):
    initial, plan, s, owned, change = recomputed_output_case()
    if name == "another field is unknown":
        change["after_unknown"]["location"] = True
    elif name == "output is kept but unknown":
        change["after"]["output"] = {"example": "value"}
        planned_ws = [r for r in plan["planned_values"]["root_module"]["child_modules"][0]["child_modules"][0]["resources"]
                      if r["address"] == WS][0]
        planned_ws["values"]["output"] = {"example": "value"}
    elif name == "the unknown output hides a changed field":
        change["after"]["tags"] = {"environment": "another"}
        for r in plan["planned_values"]["root_module"]["child_modules"][0]["child_modules"][0]["resources"]:
            if r["address"] == WS:
                r["values"]["tags"] = {"environment": "another"}
    else:
        change["after"]["body"]["properties"]["features"]["disableLocalAuth"] = False
        for r in plan["planned_values"]["root_module"]["child_modules"][0]["child_modules"][0]["resources"]:
            if r["address"] == WS:
                r["values"]["body"]["properties"]["features"]["disableLocalAuth"] = False
    with pytest.raises(ValueError):
        repair(initial, plan, s, owned)


def test_repair_refuses_an_unknown_output_on_a_non_azapi_target():
    initial, plan, s, owned, change = recomputed_output_case()
    g_target = s["targets"][WS]
    s["targets"][WS] = dict(g_target, type="azurerm_example")
    with pytest.raises(ValueError):
        repair(initial, plan, s, owned)


@pytest.mark.parametrize("name,mutate", [
    ("parent changed to another resource", lambda p: edit(LOCK, "parent_id", GROUP_ID, "after")(p)),
    ("parent was already set at create", None),
    ("extra attribute changed on the lock", lambda p: edit(LOCK, "ignore_missing_property", False, "after")(p)),
    ("output carries a value", lambda p: edit(LOCK, "output", {"a": 1}, "after")(p)),
    ("lock level changed", lambda p: (edit(LOCK, "body", {"properties": {"level": "ReadOnly"}}, "after")(p),
                                      edit(LOCK, "body", {"properties": {"level": "ReadOnly"}}, "before")(p))),
])
def test_repair_still_refuses_other_lock_changes(name, mutate):
    initial, plan, s, owned = repair_case()
    if mutate is None:
        changes(initial)[LOCK]["after"]["parent_id"] = GROUP_ID
        planned(initial)[LOCK]["values"]["parent_id"] = GROUP_ID
    else:
        mutate(plan)
        if name == "extra attribute changed on the lock" or name == "output carries a value":
            changes(plan)[LOCK]["before"] = copy.deepcopy(changes(plan)[LOCK]["after"])
    with pytest.raises(ValueError):
        repair(initial, plan, s, owned)


def test_repair_still_refuses_a_changed_parent_on_a_non_lock_target():
    initial, plan, s, owned = repair_case()
    changes(initial)[WS]["after"]["parent_id"] = None
    planned(initial)[WS]["values"]["parent_id"] = None
    with pytest.raises(ValueError):
        repair(initial, plan, s, owned)
