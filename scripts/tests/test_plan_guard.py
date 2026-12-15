"""Synthetic saved plans only. No network, credentials, provider or state backend."""
import copy
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plan_guard as g  # noqa: E402

SUB = "training"
GROUP = "rg-synthetic"
BASE = f"/subscriptions/{SUB}/resourceGroups/{GROUP}/providers/"
IDENTITY = "azurerm_user_assigned_identity.example"
LOCK = "azurerm_management_lock.example"
IDs = {IDENTITY: BASE + "Microsoft.ManagedIdentity/userAssignedIdentities/proof"}
IDs[LOCK] = IDs[IDENTITY] + "/providers/Microsoft.Authorization/locks/hold"
KIT = Path(__file__).resolve().parents[2] / "infra/tests/azure/managed-identity"
CREDENTIALS = {f"azurerm_federated_identity_credential.slot_{i:02d}[0]": credential
               for i, credential in enumerate(json.loads((KIT / "managed-identity.tfvars.json").read_bytes())
                                              ["federated_credentials"], 1)}
for slot, credential in CREDENTIALS.items():
    IDs[slot] = IDs[IDENTITY] + "/federatedIdentityCredentials/" + credential["name"]
PROVIDER = "registry.terraform.io/hashicorp/azurerm"


def scope():
    return {
        "service": "managed-identity", "group": GROUP, "revision": "a" * 40,
        "subscription_sha256": g.sha256(SUB.encode()), "inventory_sha256": "b" * 64,
        "accepted_gaps": [],
        "expires": 2000000000, "approved_by": "test owner", "change": "example",
        "operations": ["create", "retry", "repair", "unlock", "destroy", "destroy-retry", "group-cleanup", "delete-probe", "drift-test"],
        "drift_address": IDENTITY, "prerequisites": [], "temporary_ids": list(IDs.values()),
        "targets": {k: {"type": k.split(".")[0], "name": v.split("/")[-1], "id": v} for k, v in IDs.items()},
    }


def saved(operation="create"):
    resources, changes, owned = [], [], {}
    for address in IDs:
        if operation.startswith("destroy") and address == LOCK:
            continue
        identity = address == IDENTITY
        meta = {"mode": "managed", "address": address, "provider_name": PROVIDER,
                "type": address.split(".")[0], "name": "example"}
        values = {"name": IDs[address].split("/")[-1]}
        if identity:
            values["tags"] = {"owner": "test", "environment": "test", "cost_centre": "test", "data_classification": "test"}
            values["resource_group_name"] = GROUP
        elif address in CREDENTIALS:
            meta.update(name=address.split(".")[1].split("[")[0], index=0)
            values.update(CREDENTIALS[address], parent_id=IDs[IDENTITY], audience=["api://AzureADTokenExchange"])
        else:
            values.update(scope=IDs[IDENTITY], lock_level="CanNotDelete")
        action = {"create": "create", "retry": "no-op" if identity else "create",
                  "repair": "update" if identity else "no-op", "unlock": "delete" if address == LOCK else "no-op",
                  "destroy": "delete", "destroy-retry": "delete"}[operation]
        before = None
        if action != "create":
            values["id"] = IDs[address]
            before = copy.deepcopy(values)
            owned[address] = IDs[address]
        if action == "update":
            before["tags"]["owner"] = "drifted"
        after = values if action != "delete" else None
        if after:
            resources.append(dict(meta, values=after))
        changes.append(dict(meta, change={"before": before, "after": after, "actions": [action],
                                         "after_unknown": {"id": True} if action == "create" else {}}))
    return {"format_version": "1.2", "terraform_version": "1.17.3", "applyable": True,
            "variables": {"subscription_id": {"value": SUB}, "lock": {"value": None if operation == "unlock" else "hold"}},
            "complete": True, "errored": False, "configuration": {"root_module": {}},
            "planned_values": {"root_module": {"resources": resources}}, "resource_changes": changes}, owned


def validate(op, p, owned, s=None):
    return g.validate_plan(op, p, s or scope(), owned, saved()[0] if op != "create" else None)


@pytest.mark.parametrize("op", ["create", "retry", "repair", "unlock", "destroy", "destroy-retry"])
def test_authorised_operations(op):
    plan, owned = saved(op)
    validate(op, plan, owned)


@pytest.mark.skipif(not (g.shutil.which("opa") and g.shutil.which("checkov")), reason="needs OPA and Checkov")
@pytest.mark.parametrize("op", sorted(g.FILES))
def test_each_permitted_plan_meets_its_policy_contract(tmp_path, op):
    plan, owned = saved(op)
    validate(op, plan, owned)
    s = scope()
    snapshot = tmp_path / "plan.json"
    snapshot.write_bytes(g.canonical(plan))
    if op in g.CLEANUP:
        assert g.deletion_checks(op, plan, s, snapshot) == ["owned-temporary-ids", "authorised-" + op]
    else:
        result = g.plan_targets.evaluate(s["service"], plan, snapshot, s["targets"], "checkov")
        assert result == ["CKV_AAC_MI_003", "GR-003"]


@pytest.mark.parametrize("op,mutate", [
    ("retry", lambda r: r[0]["change"]["after"]["tags"].update(owner="different")),
    ("retry", lambda r: r[1]["change"]["after"].update(lock_level="ReadOnly")),
    ("repair", lambda r: r[1]["change"].update(actions=["update"])),
    ("repair", lambda r: r[0]["change"]["after"]["tags"].update(environment="another")),
    ("create", lambda r: r[0]["change"].update(actions=["delete", "create"])),
    ("create", lambda r: r[0].update(address="azurerm_user_assigned_identity.other")),
    ("create", lambda r: r[0].update(provider_name="unreviewed")),
    ("create", lambda r: r[0]["change"].update(importing={"id": "existing"})),
    ("create", lambda r: r.append(r[0])),
    ("unlock", lambda r: r[0]["change"].update(actions=["delete"], after=None)),
    ("destroy", lambda r: r[0]["change"]["before"].update(id=BASE+"shared")),
    ("destroy-retry", lambda r: r[0]["change"].update(actions=["create"])),
])
def test_changes_rejected(op, mutate):
    plan, owned = saved(op)
    mutate(plan["resource_changes"])
    with pytest.raises(ValueError):
        validate(op, plan, owned)


def test_wrong_drift_target_and_unknowns():
    plan, owned = saved("repair")
    with pytest.raises(ValueError):
        validate("repair", plan, owned, dict(scope(), drift_address=LOCK))
    plan["resource_changes"][0]["change"]["after_unknown"] = {"tags": {"owner": True}}
    with pytest.raises(ValueError):
        validate("repair", plan, owned)


@pytest.mark.parametrize("op", ["unlock", "destroy", "destroy-retry"])
def test_disallow_unowned_or_unauthorised_teardown(op):
    plan, owned = saved(op)
    for ids, s in [({}, scope()), (owned, dict(scope(), temporary_ids=[])),
                   (owned, dict(scope(), operations=["create"]))]:
        with pytest.raises(ValueError):
            validate(op, plan, ids, s)


def test_real_checkout_inventory_is_a_hold():
    with pytest.raises(ValueError, match="inventory"):
        g.inventory("b" * 64, [], "managed-identity")


def test_expired_or_replaced_permission(tmp_path, monkeypatch):
    file = tmp_path / "scope.json"
    file.write_text(json.dumps(scope()))
    monkeypatch.setenv("AAC_PLAN_SCOPE", str(file))
    monkeypatch.setenv("AAC_PLAN_SCOPE_SHA256", g.sha256(file.read_bytes()))
    monkeypatch.setattr(g.time, "time", lambda: 1999999999)
    assert g.authority(tmp_path / "work", "managed-identity", GROUP, SUB, "a"*40) == scope()
    monkeypatch.setattr(g.time, "time", lambda: 2000000000)
    with pytest.raises(ValueError):
        g.authority(tmp_path / "work", "managed-identity", GROUP, SUB, "a"*40)
    file.write_text(json.dumps(dict(scope(), expires=2100000000)))
    with pytest.raises(ValueError):
        g.authority(tmp_path / "work", "managed-identity", GROUP, SUB, "a"*40)


@pytest.mark.parametrize("fault", ["missing group", "foreign scope", "unknown group", "lock", "hidden action"])
def test_even_a_safe_target_must_be_in_scope(fault):
    plan, owned = saved()
    change = plan["resource_changes"][0]["change"]
    if fault == "missing group":
        change["after"].pop("resource_group_name")
    elif fault == "foreign scope":
        change["after"]["id"] = BASE + "shared"
    elif fault == "unknown group":
        change["after_unknown"]["resource_group_name"] = True
    elif fault == "lock":
        plan["resource_changes"][1]["change"]["after"]["scope"] = BASE + "shared"
    else:
        plan["action_invocations"] = {}
    with pytest.raises(ValueError):
        validate("create", plan, owned)


@pytest.mark.parametrize("missing", ["repair", "unlock", "destroy", "drift-test", "delete-probe"])
def test_refuse_before_work_without_all_required_permissions(missing):
    s = scope()
    s["operations"].remove(missing)
    with pytest.raises(ValueError):
        g.mandatory(s, True)


@pytest.mark.parametrize("op", ["create", "retry", "repair", "unlock", "destroy", "destroy-retry"])
def test_saved_provider_subscription_must_match_scope(op):
    plan, owned = saved(op)
    for variables in ({}, {"subscription_id": {"value": "elsewhere"}}):
        plan["variables"] = variables
        with pytest.raises(ValueError):
            validate(op, plan, owned)


@pytest.mark.parametrize("op", ["retry", "repair", "unlock", "destroy", "destroy-retry"])
def test_other_inputs_may_not_change_between_saved_plans(op):
    plan, owned = saved(op)
    plan["variables"] = {"subscription_id": {"value": SUB}, "another": {"value": "changed"}}
    with pytest.raises(ValueError):
        validate(op, plan, owned)


def event_hubs_removal():
    return {"resource_changes": [
        {"mode": "managed", "type": kind, "address": kind + ".example", "change": {"actions": ["delete"]}}
        for kind in ("azurerm_eventhub_namespace", "azurerm_eventhub")]}


@pytest.mark.skipif(not g.shutil.which("opa"), reason="needs OPA")
def test_event_hubs_requires_both_denial_and_approval(tmp_path):
    snapshot = tmp_path / "plan.json"
    plan = event_hubs_removal()
    snapshot.write_bytes(g.canonical(plan))
    s = dict(scope(), service="event-hubs")
    assert "EH-STD-011" in g.deletion_checks("destroy", plan, s, snapshot)
    with pytest.raises(ValueError):
        g.deletion_checks("destroy-retry", plan, dict(s, approved_by=""), snapshot)


@pytest.mark.parametrize("denied", [[], ["EH-STD-011 azurerm_eventhub.example: denied"]])
def test_missing_event_hubs_denial_holds(tmp_path, monkeypatch, denied):
    report = g.canonical({"result": [{"expressions": [{"value": denied}]}]})
    monkeypatch.setattr(g, "run", lambda *a: report)
    with pytest.raises(ValueError):
        g.deletion_checks("destroy", event_hubs_removal(), dict(scope(), service="event-hubs"), tmp_path / "plan.json")


@pytest.mark.parametrize("changed", [None, "ReadOnly", ""])
def test_lock_removal_refuses_an_unexpected_safeguard(changed):
    plan, owned = saved("unlock")
    plan["resource_changes"][1]["change"]["before"]["lock_level"] = changed
    with pytest.raises(ValueError):
        validate("unlock", plan, owned)


def test_inline_azapi_lock_must_protect_the_approved_primary():
    target = dict(scope()["targets"][LOCK], type="azapi_resource")
    values = {"parent_id": IDs[IDENTITY], "body": {"properties": {"level": "CanNotDelete"}}}
    g.approved_lock(scope(), target, values)
    for bad in (dict(values, parent_id=BASE + "shared"), dict(values, body={"properties": {"level": "ReadOnly"}})):
        with pytest.raises(ValueError):
            g.approved_lock(scope(), target, bad)


@pytest.mark.parametrize("offset,allowed", [(1, True), (86400, True), (86401, False), (10 ** 9, False),
                                            (0, False), (-1, False), (True, False), (1.5, False)])
def test_scope_cannot_outlive_a_day(tmp_path, monkeypatch, offset, allowed):
    now = 1900000000
    expires = offset if isinstance(offset, (bool, float)) else now + offset
    file = tmp_path / "scope.json"
    file.write_text(json.dumps(dict(scope(), expires=expires)))
    monkeypatch.setenv("AAC_PLAN_SCOPE", str(file))
    monkeypatch.setenv("AAC_PLAN_SCOPE_SHA256", g.sha256(file.read_bytes()))
    monkeypatch.setattr(g.time, "time", lambda: now)
    if allowed:
        assert g.authority(tmp_path / "work", "managed-identity", GROUP, SUB, "a" * 40)["expires"] == expires
    else:
        with pytest.raises(ValueError):
            g.authority(tmp_path / "work", "managed-identity", GROUP, SUB, "a" * 40)


@pytest.mark.parametrize("error", [
    RuntimeError("x"), ZeroDivisionError(), OverflowError(), StopIteration(), UnicodeDecodeError("utf-8", b"", 0, 1, "x"),
    subprocess.TimeoutExpired("x", 1), json.JSONDecodeError("x", "y", 0), MemoryError(),
])
def test_any_unexpected_error_holds_and_leaves_a_record(tmp_path, monkeypatch, capsys, error):
    import io
    from types import SimpleNamespace

    def explode(*args):
        raise error

    monkeypatch.setattr(g.sys, "argv", ["guard", "create", "managed-identity", str(tmp_path)])
    monkeypatch.setattr(g.sys, "stdin", SimpleNamespace(buffer=io.BytesIO(b"test\0")))
    monkeypatch.setattr(g, "decide", explode)
    assert g.main() == 1
    out, err = capsys.readouterr()
    assert out == "" and "Decision refused" in err and "Traceback" not in err
    line, = (tmp_path / "decisions.jsonl").read_text().splitlines()
    assert json.loads(line)["outcome"] == "hold"


def test_a_scope_that_still_has_the_review_list_is_refused(tmp_path, monkeypatch):
    file = tmp_path / "scope.json"
    monkeypatch.setenv("AAC_PLAN_SCOPE", str(file))
    monkeypatch.setattr(g.time, "time", lambda: 1999999999)
    for data, allowed in ((scope(), True), (dict(scope(), review_these={}), False)):
        file.write_text(json.dumps(data))
        monkeypatch.setenv("AAC_PLAN_SCOPE_SHA256", g.sha256(file.read_bytes()))
        if allowed:
            assert g.authority(tmp_path / "work", "managed-identity", GROUP, SUB, "a" * 40)
        else:
            with pytest.raises(ValueError):
                g.authority(tmp_path / "work", "managed-identity", GROUP, SUB, "a" * 40)
