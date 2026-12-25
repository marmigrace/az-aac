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


@pytest.fixture
def acr_scope():
    group = "rg-aactest-acr-test-eus-001"
    prefix = f"/subscriptions/{SUB}/resourceGroups/{group}/providers"
    registry = "craactesttesteus001"
    endpoint = f"pep-{registry}"
    registry_address = "module.registry.azurerm_container_registry.this"
    endpoint_address = "azurerm_private_endpoint.registry"
    s = dict(scope(), service="container-registry", group=group, drift_address=registry_address, targets={
        registry_address: {"type": g.REGISTRY, "name": registry,
                           "id": f"{prefix}/Microsoft.ContainerRegistry/registries/{registry}"},
        endpoint_address: {"type": g.PRIVATE_ENDPOINT, "name": endpoint,
                           "id": f"{prefix}/Microsoft.Network/privateEndpoints/{endpoint}"},
    })
    s["operations"] = ["create", "repair", "drift-test", "group-cleanup", "delete-registry", "acr-private-endpoint"]
    layout = g.acr_layout(s)
    s["prerequisites"] = [layout[k] for k in ("vnet", "subnet", "zone", "link")]
    s["temporary_ids"] = [t["id"] for t in s["targets"].values()] + s["prerequisites"] + [layout["nic"]]
    return s, layout


@pytest.mark.parametrize("fault", [None, "mode", "old scope", "nic", "subnet", "approval"])
def test_acr_network_scope_is_exact_before_lifecycle(tmp_path, monkeypatch, acr_scope, fault):
    s, layout = acr_scope
    monkeypatch.setenv("AAC_ACR_PRIVATE_ENDPOINT", "0" if fault == "mode" else "1")
    if fault == "old scope":
        s["targets"].pop("azurerm_private_endpoint.registry")
        s["operations"].remove("acr-private-endpoint")
        s["prerequisites"] = []
        s["temporary_ids"] = [layout["registry"]]
    elif fault == "nic":
        s["temporary_ids"].remove(layout["nic"])
        s["temporary_ids"].append(layout["nic"] + "-foreign")
    elif fault == "subnet":
        s["prerequisites"].remove(layout["subnet"])
        s["temporary_ids"].remove(layout["subnet"])
    elif fault == "approval":
        s["operations"].remove("acr-private-endpoint")
    path = tmp_path / "scope.json"
    path.write_bytes(g.canonical(s))
    monkeypatch.setenv("AAC_PLAN_SCOPE", str(path))
    monkeypatch.setenv("AAC_PLAN_SCOPE_SHA256", g.file_hash(path))
    monkeypatch.setattr(g.time, "time", lambda: s["expires"] - 1)
    if fault is None:
        assert g.authority(tmp_path / "work", s["service"], s["group"], SUB, s["revision"]) == s
    else:
        with pytest.raises(ValueError):
            g.authority(tmp_path / "work", s["service"], s["group"], SUB, s["revision"])


@pytest.mark.parametrize("fault", [None, "target", "subnet", "zone", "tag", "nic", "unknown"])
def test_acr_endpoint_plan_requires_exact_network_inputs(acr_scope, fault):
    s, layout = acr_scope
    target = s["targets"]["azurerm_private_endpoint.registry"]
    values = {
        "name": target["name"], "resource_group_name": s["group"], "subnet_id": layout["subnet"],
        "custom_network_interface_name": layout["nic"].rsplit("/", 1)[1],
        "private_service_connection": [{"private_connection_resource_id": layout["registry"],
                                        "subresource_names": ["registry"], "is_manual_connection": True,
                                        "request_message": "Review the disposable registry private endpoint."}],
        "private_dns_zone_group": [{"name": "default", "private_dns_zone_ids": [layout["zone"]]}],
        "tags": dict.fromkeys(("cost_centre", "owner", "environment", "data_classification"), "synthetic"),
    }
    # The provider can assign the private address and the child zone group ID.
    unknown = {"private_service_connection": [{"private_ip_address": True}],
               "private_dns_zone_group": [{"id": True}]}
    if fault == "target":
        values["private_service_connection"][0]["private_connection_resource_id"] = layout["endpoint"]
    elif fault == "subnet":
        values["subnet_id"] = layout["vnet"]
    elif fault == "zone":
        values["private_dns_zone_group"][0]["private_dns_zone_ids"] = [layout["zone"] + "-foreign"]
    elif fault == "tag":
        values["tags"].pop("owner")
    elif fault == "nic":
        values["custom_network_interface_name"] += "-foreign"
    elif fault == "unknown":
        unknown["private_dns_zone_group"][0]["private_dns_zone_ids"] = [True]
    if fault is None:
        g.scoped_values(s, target, values, unknown)
        _, _, selected, checks = g.plan_targets.policy_contract(s["service"], s["targets"])
        assert selected == {"registries": {s["drift_address"]}}
        assert {address for address, _ in checks} == {s["drift_address"]}
    else:
        with pytest.raises(ValueError):
            g.scoped_values(s, target, values, unknown)


@pytest.mark.parametrize("fault", [None, "foreign", "child", "nic", "state", "lock", "wrong registry", "unmarked",
                                   "retargeted link", "external zone", "pending zone"])
def test_acr_endpoint_cleanup_binds_state_and_companions(monkeypatch, acr_scope, fault):
    s, layout = acr_scope
    members = {layout[key] for key in ("registry", "endpoint", "nic", "vnet", "zone")}
    if fault == "foreign":
        members.add(layout["registry"] + "-foreign")
    monkeypatch.setattr(g, "current_ids", lambda group: members)
    monkeypatch.setenv("AAC_PLAN_SCOPE_SHA256", "c" * 64)
    owned = {address: t["id"] for address, t in s["targets"].items()}
    if fault == "state":
        owned.pop("azurerm_private_endpoint.registry")
    monkeypatch.setattr(g, "state_ids", lambda _: owned)

    def read(*args):
        if args[:4] == ("az", "network", "vnet", "subnet"):
            return g.canonical([layout["subnet"]])
        if args[:5] == ("az", "network", "private-dns", "link", "vnet"):
            return g.canonical([layout["link"] + ("-foreign" if fault == "child" else "")])
        if args[:4] == ("az", "resource", "show", "--ids"):
            if args[4] in (layout["vnet"], layout["zone"]):
                return g.canonical({"id": args[4], "tags": {"aac-plan-scope": ("d" if fault == "unmarked" else "c") * 64}})
            if args[4] == layout["link"]:
                vnet = layout["vnet"] + ("-foreign" if fault == "retargeted link" else "")
                return g.canonical({"properties": {"virtualNetwork": {"id": vnet}, "registrationEnabled": False}})
            assert args[4] == layout["endpoint"]
            return g.canonical({"id": layout["endpoint"], "properties": {
                "networkInterfaces": [{"id": layout["nic"] + ("-foreign" if fault == "nic" else "")}],
                "privateLinkServiceConnections": [{"properties": {"privateLinkServiceId": layout["registry"]}}],
            }})
        if args[:4] == ("az", "rest", "--method", "get"):
            if fault == "pending zone":
                return g.canonical({"value": []})
            zone = layout["zone"] + ("-foreign" if fault == "external zone" else "")
            return g.canonical({"value": [{"name": "default", "properties": {
                "privateDnsZoneConfigs": [{"properties": {"privateDnsZoneId": zone}}],
            }}]})
        assert args[:3] == ("az", "lock", "list")
        return g.canonical([{"name": "foreign"}] if fault == "lock" else [])

    monkeypatch.setattr(g, "run", read)
    if fault in (None, "pending zone"):
        g.group_cleanup(s, "original", layout["registry"], Path("synthetic"), "prepared")
        if fault == "pending zone":
            with pytest.raises(ValueError):
                g.acr_nic(layout, members, require_zone=True)
    else:
        with pytest.raises(ValueError):
            owner = layout["registry"] + "-foreign" if fault == "wrong registry" else layout["registry"]
            g.group_cleanup(s, "original", owner, Path("synthetic"), "prepared")


@pytest.mark.parametrize("foreign", [False, True])
def test_acr_zone_delete_refuses_unowned_records(monkeypatch, acr_scope, foreign):
    s, layout = acr_scope
    records = [{"name": "@", "type": "Microsoft.Network/privateDnsZones/SOA"}]
    if foreign:
        records.append({"name": "other", "type": "Microsoft.Network/privateDnsZones/A"})

    def read(*args):
        assert args[:5] == ("az", "network", "private-dns", "record-set", "list")
        assert args[args.index("-z") + 1] == "privatelink.azurecr.io"
        return g.canonical(records)

    monkeypatch.setattr(g, "run", read)
    if foreign:
        with pytest.raises(ValueError, match="unexpected private DNS records"):
            g.acr_empty_zone(s, layout)
    else:
        g.acr_empty_zone(s, layout)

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


PG_SERVER = BASE + "Microsoft.DBforPostgreSQL/flexibleServers/pg"
PG_CONFIG = PG_SERVER + "/configurations/require_secure_transport"
PG_LOCK = PG_SERVER + "/providers/Microsoft.Authorization/locks/lock-CanNotDelete"
PG_OBJECT = "00000000-0000-0000-0000-000000000003"
PG_DRIFT = "azurerm_postgresql_flexible_server_configuration.drift"
# Every resource the PostgreSQL kit plans, with the ID formats the pinned provider documents.
# A diagnostic setting ID is "<resource ID>|<name>". An administrator has no name argument.
PG_TARGETS = {
    "azurerm_postgresql_flexible_server.this": ("pg", PG_SERVER),
    PG_DRIFT: ("require_secure_transport", PG_CONFIG),
    "azurerm_postgresql_flexible_server_active_directory_administrator.this": (PG_OBJECT, PG_SERVER + "/administrators/" + PG_OBJECT),
    "azurerm_private_endpoint.this": ("pep-pg", BASE + "Microsoft.Network/privateEndpoints/pep-pg"),
    "azurerm_management_lock.this": ("lock-CanNotDelete", PG_LOCK),
    "azurerm_monitor_diagnostic_setting.this": ("diag-pg", PG_SERVER + "|diag-pg"),
}


def postgresql_scope():
    ids = [resource_id for _, resource_id in PG_TARGETS.values()]
    return dict(scope(), service="postgresql-flexible-server", drift_address=PG_DRIFT, temporary_ids=ids,
                targets={k: {"type": k.split(".")[0], "name": n, "id": v} for k, (n, v) in PG_TARGETS.items()})


def test_the_full_postgresql_target_set_has_a_policy_contract_and_a_lifecycle():
    s = postgresql_scope()
    directory, policies, selected, checks = g.plan_targets.policy_contract(s["service"], s["targets"])
    assert directory == "postgresql" and checks
    assert not any(a.startswith(("azurerm_management_lock", "azurerm_monitor")) for a, _ in checks)
    g.mandatory(s, True)


@pytest.mark.parametrize("missing", ["unlock", "delete-probe", "lock"])
def test_a_postgresql_scope_without_lock_authority_is_refused(missing):
    s = postgresql_scope()
    if missing == "lock":
        del s["targets"]["azurerm_management_lock.this"]
    else:
        s["operations"] = [x for x in s["operations"] if x != missing]
    with pytest.raises(ValueError):
        g.mandatory(s, True)


def test_the_postgresql_lock_must_protect_the_server_not_the_setting_the_drift_step_changes():
    target = postgresql_scope()["targets"]["azurerm_management_lock.this"]
    values = {"scope": PG_SERVER, "lock_level": "CanNotDelete"}
    g.approved_lock(postgresql_scope(), target, values)
    for bad in (dict(values, scope=PG_CONFIG), dict(values, lock_level="ReadOnly")):
        with pytest.raises(ValueError):
            g.approved_lock(postgresql_scope(), target, bad)


def authorise(tmp_path, monkeypatch, s):
    file = tmp_path / "scope.json"
    file.write_text(json.dumps(dict(s, expires=1900000100)))
    monkeypatch.setenv("AAC_PLAN_SCOPE", str(file))
    monkeypatch.setenv("AAC_PLAN_SCOPE_SHA256", g.sha256(file.read_bytes()))
    monkeypatch.setattr(g.time, "time", lambda: 1900000000)
    return g.authority(tmp_path / "work", s["service"], GROUP, SUB, "a" * 40)


def test_a_scope_may_name_a_diagnostic_setting_by_the_providers_resource_and_name_id(tmp_path, monkeypatch):
    authorise(tmp_path, monkeypatch, postgresql_scope())


@pytest.mark.parametrize("address,bad", [
    ("azurerm_monitor_diagnostic_setting.this", PG_SERVER + "/diag-pg"),
    ("azurerm_monitor_diagnostic_setting.this", PG_SERVER + "|x|diag-pg"),
    ("azurerm_monitor_diagnostic_setting.this", PG_SERVER + "/..|diag-pg"),
    ("azurerm_monitor_diagnostic_setting.this", PG_SERVER + "|other"),
    ("azurerm_private_endpoint.this", BASE + "Microsoft.Network/privateEndpoints|pep-pg"),
])
def test_a_pipe_is_accepted_only_as_the_diagnostic_setting_separator(tmp_path, monkeypatch, address, bad):
    s = postgresql_scope()
    s["temporary_ids"] = [bad if i == s["targets"][address]["id"] else i for i in s["temporary_ids"]]
    s["targets"][address]["id"] = bad
    with pytest.raises(ValueError):
        authorise(tmp_path, monkeypatch, s)


PG_SUBNET = BASE + "Microsoft.Network/virtualNetworks/vnet/subnets/snet"
PG_ZONE = BASE + "Microsoft.Network/privateDnsZones/privatelink.postgres.database.azure.com"


def postgresql_saved(operation):
    """A create plan, or the unlock plan over state holding the provider's ID formats."""
    s = postgresql_scope()
    s["temporary_ids"] = s["temporary_ids"] + [PG_SUBNET, PG_ZONE]
    group = {"resource_group_name": GROUP}
    desired = {
        "azurerm_postgresql_flexible_server": dict(group, name="pg"),
        "azurerm_postgresql_flexible_server_configuration": {"name": "require_secure_transport", "server_id": PG_SERVER, "value": "on"},
        "azurerm_postgresql_flexible_server_active_directory_administrator": dict(group, server_name="pg", object_id=PG_OBJECT),
        "azurerm_private_endpoint": dict(group, name="pep-pg", subnet_id=PG_SUBNET,
                                         private_service_connection=[{"private_connection_resource_id": PG_SERVER}],
                                         private_dns_zone_group=[{"name": "default", "private_dns_zone_ids": [PG_ZONE]}]),
        "azurerm_management_lock": {"name": "lock-CanNotDelete", "scope": PG_SERVER, "lock_level": "CanNotDelete"},
        "azurerm_monitor_diagnostic_setting": {"name": "diag-pg", "target_resource_id": PG_SERVER},
    }
    resources, changes, owned = [], [], {}
    for address, (_, resource_id) in PG_TARGETS.items():
        kind, name = address.split(".")
        meta = {"mode": "managed", "address": address, "provider_name": PROVIDER, "type": kind, "name": name}
        values, before, action = dict(desired[kind]), None, "create"
        if operation == "unlock":
            values["id"] = owned[address] = resource_id
            before = copy.deepcopy(values)
            action = "delete" if kind == "azurerm_management_lock" else "no-op"
        after = None if action == "delete" else values
        if after:
            resources.append(dict(meta, values=after))
        changes.append(dict(meta, change={"before": before, "after": after, "actions": [action], "after_unknown": {}}))
    return s, {"format_version": "1.2", "applyable": True, "complete": True, "errored": False,
               "variables": {"subscription_id": {"value": SUB}, "lock": {"value": None if operation == "unlock" else "hold"}},
               "configuration": {"root_module": {}}, "planned_values": {"root_module": {"resources": resources}},
               "resource_changes": changes}, owned


def test_a_locked_postgresql_server_can_be_unlocked_from_the_providers_state_ids():
    s, plan, owned = postgresql_saved("unlock")
    g.validate_plan("unlock", plan, s, owned, postgresql_saved("create")[1])


@pytest.mark.parametrize("resource,field,value", [
    ("azurerm_monitor_diagnostic_setting", "target_resource_id", BASE + "Microsoft.DBforPostgreSQL/flexibleServers/shared"),
    ("azurerm_monitor_diagnostic_setting", "name", "other"),
    ("azurerm_postgresql_flexible_server_active_directory_administrator", "object_id", "00000000-0000-0000-0000-000000000009"),
    ("azurerm_management_lock", "scope", PG_CONFIG),
])
def test_postgresql_unlock_refuses_a_resource_outside_the_approved_set(resource, field, value):
    s, plan, owned = postgresql_saved("unlock")
    change, = [r["change"] for r in plan["resource_changes"] if r["type"] == resource]
    change["before"][field] = value
    if change["after"]:
        change["after"][field] = value
    with pytest.raises(ValueError):
        g.validate_plan("unlock", plan, s, owned, postgresql_saved("create")[1])


def test_a_diagnostic_setting_must_sit_on_the_exact_resource_it_names():
    s = postgresql_scope()
    target = dict(s["targets"]["azurerm_monitor_diagnostic_setting.this"], id=PG_CONFIG + "|diag-pg")
    with pytest.raises(ValueError):
        g.scoped_values(s, target, {"name": "diag-pg", "target_resource_id": PG_SERVER}, {})


@pytest.mark.parametrize("field,value", [
    ("server_name", "someone-elses-server"), ("server_name", None), ("object_id", "00000000-0000-0000-0000-000000000009"),
])
def test_a_postgresql_create_refuses_an_administrator_outside_the_signed_server(field, value):
    s, plan, _ = postgresql_saved("create")
    # Create is the first operation, so nothing is owned yet. The unchanged plan passes.
    g.validate_plan("create", plan, s, {})
    # planned_values and the change share one dictionary, so both hold the bad value.
    change, = [r["change"] for r in plan["resource_changes"] if r["type"] == g.PG_ADMINISTRATOR]
    change["after"][field] = value
    with pytest.raises(ValueError):
        g.validate_plan("create", plan, s, {})


def test_the_postgresql_administrator_id_must_sit_under_the_signed_server():
    s = postgresql_scope()
    target = s["targets"]["azurerm_postgresql_flexible_server_active_directory_administrator.this"]
    after = {"object_id": PG_OBJECT, "server_name": "pg", "resource_group_name": GROUP}
    g.scoped_values(s, target, after, {})
    with pytest.raises(ValueError):
        g.scoped_values(s, dict(target, id=PG_SERVER + "2/administrators/" + PG_OBJECT), after, {})


@pytest.mark.parametrize("count", [0, 2])
def test_the_locked_postgresql_server_must_be_the_only_one(count):
    s = postgresql_scope()
    server = s["targets"].pop("azurerm_postgresql_flexible_server.this")
    for n in range(count):
        s["targets"]["azurerm_postgresql_flexible_server.s%d" % n] = server
    with pytest.raises(ValueError):
        g.primary_id(s)


def test_a_diagnostic_setting_name_with_a_slash_is_refused(tmp_path, monkeypatch):
    s = postgresql_scope()
    target = s["targets"]["azurerm_monitor_diagnostic_setting.this"]
    s["temporary_ids"].remove(target["id"])
    target.update(name="diag/pg", id=PG_SERVER + "|diag/pg")
    s["temporary_ids"].append(target["id"])
    with pytest.raises(ValueError):
        authorise(tmp_path, monkeypatch, s)


PG_KIND = "azurerm_postgresql_flexible_server"
PG_SELF = {"references": [PG_KIND + ".this.id", PG_KIND + ".this"]}
PG_ENDPOINT = "azurerm_private_endpoint"


def real_shape(operation):
    """The saved plans as Terraform writes them. The create plan's unknowns match a plan captured from the
    test subscription on 26 December 2026: each child lacks the server's ID, and the endpoint has two outputs."""
    s, plan, owned = postgresql_saved(operation)
    s = copy.deepcopy(s)
    config = []
    for r in plan["resource_changes"]:
        field, change = g.PG_SERVER_INPUT.get(r["type"]), r["change"]
        expression = {field: PG_SELF} if field else {}
        if r["type"] == PG_ENDPOINT:
            expression = {"private_service_connection": [{field: PG_SELF}]}
        config.append({"mode": "managed", "address": r["address"], "expressions": expression})
        values = change["after"] or change["before"]
        if r["type"] == PG_ENDPOINT:
            connection, = values["private_service_connection"]
            if operation == "create":
                connection.pop(field)
                change["after_unknown"] = {"id": True, "network_interface": True,
                                           "private_dns_zone_group": [{"id": True, "private_dns_zone_ids": [False]}],
                                           "private_service_connection": [{field: True, "private_ip_address": True}]}
            else:
                connection["private_ip_address"] = "198.51.100.4"
                values["private_dns_zone_group"][0]["id"] = "zone-group"
                values["network_interface"] = [{"id": "nic", "name": "nic"}]
                change["before"] = copy.deepcopy(values)
        elif operation == "create":
            change["after_unknown"] = {"id": True, **({field: True} if field else {})}
            if field:
                values.pop(field)
    plan["configuration"] = {"root_module": {"resources": config}}
    return s, plan, owned


def of_type(items, kind):
    item, = [r for r in items if (r.get("type") or r["address"].split(".")[0]) == kind]
    return item


def test_the_real_postgresql_create_plan_passes_with_only_the_server_id_unknown():
    s, plan, _ = real_shape("create")
    g.validate_plan("create", plan, s, {})
    _, derived = g.create_allowances("create", plan, s)
    assert {a.split(".")[0]: set(f) for a, f in derived.items()} == {k: {v} for k, v in g.PG_SERVER_INPUT.items()}


def test_the_real_postgresql_unlock_plan_passes_against_its_create_plan():
    s, plan, owned = real_shape("unlock")
    g.validate_plan("unlock", plan, s, owned, real_shape("create")[1])


@pytest.mark.parametrize("kind", list(g.PG_SERVER_INPUT))
@pytest.mark.parametrize("references", [None, ["var.other"], [PG_KIND + ".other.id", PG_KIND + ".other"],
                                        PG_SELF["references"] + ["var.other"]])
def test_an_unknown_server_id_needs_a_direct_reference_to_the_new_server(kind, references):
    s, plan, _ = real_shape("create")
    expressions = of_type(plan["configuration"]["root_module"]["resources"], kind)["expressions"]
    field = g.PG_SERVER_INPUT[kind]
    bad = {} if references is None else {field: {"references": references}}
    expressions.clear()
    expressions.update({"private_service_connection": [bad]} if kind == PG_ENDPOINT else bad)
    with pytest.raises(ValueError):
        g.validate_plan("create", plan, s, {})


@pytest.mark.parametrize("kind,field", [
    ("azurerm_management_lock", "lock_level"), ("azurerm_monitor_diagnostic_setting", "log_analytics_workspace_id"),
    ("azurerm_postgresql_flexible_server_configuration", "value"), (PG_ENDPOINT, "subnet_id"),
    (g.PG_ADMINISTRATOR, "resource_group_name"),
])
def test_no_other_postgresql_input_may_be_unknown(kind, field):
    s, plan, _ = real_shape("create")
    of_type(plan["resource_changes"], kind)["change"]["after_unknown"][field] = True
    with pytest.raises(ValueError):
        g.validate_plan("create", plan, s, {})


@pytest.mark.parametrize("field", ["is_manual_connection", "subresource_names"])
def test_no_other_endpoint_connection_input_may_be_unknown(field):
    s, plan, _ = real_shape("create")
    of_type(plan["resource_changes"], PG_ENDPOINT)["change"]["after_unknown"]["private_service_connection"][0][field] = True
    with pytest.raises(ValueError):
        g.validate_plan("create", plan, s, {})


@pytest.mark.parametrize("field,value", [("name", "other"), ("resource_group_name", "other")])
def test_an_unknown_server_id_needs_the_signed_server_in_the_same_plan(field, value):
    s, plan, _ = real_shape("create")
    of_type(plan["resource_changes"], PG_KIND)["change"]["after"][field] = value
    with pytest.raises(ValueError):
        g.postgresql_allowances(plan, s)


@pytest.mark.parametrize("address", [PG_DRIFT, "azurerm_management_lock.this", "azurerm_monitor_diagnostic_setting.this"])
def test_a_child_with_an_unknown_server_must_have_a_signed_id_on_that_server(address):
    s, plan, _ = real_shape("create")
    target = s["targets"][address]
    target["id"] = target["id"].replace("/flexibleServers/pg", "/flexibleServers/shared")
    with pytest.raises(ValueError):
        g.validate_plan("create", plan, s, {})


def test_a_known_endpoint_target_must_be_the_signed_server():
    s, plan, _ = postgresql_saved("create")
    g.validate_plan("create", plan, s, {})
    change = of_type(plan["resource_changes"], PG_ENDPOINT)["change"]
    change["after"]["private_service_connection"][0]["private_connection_resource_id"] = PG_CONFIG
    with pytest.raises(ValueError):
        g.validate_plan("create", plan, s, {})


def test_an_unlock_refuses_a_value_that_was_known_at_create_and_has_changed():
    s, plan, owned = real_shape("unlock")
    change = of_type(plan["resource_changes"], PG_ENDPOINT)["change"]
    for side in ("before", "after"):
        change[side]["private_dns_zone_group"][0]["name"] = "other"
    with pytest.raises(ValueError, match="different desired configuration"):
        g.validate_plan("unlock", plan, s, owned, real_shape("create")[1])


def test_a_value_the_create_plan_knew_is_never_dropped():
    with pytest.raises(ValueError):
        g.drop_assigned({"zone": "1"}, {"zone": "2"}, {"zone": True})
    assert g.drop_assigned({"zone": None}, {"zone": "2"}, {}) == ({"zone": None}, {"zone": "2"})
    assert g.drop_assigned({"a": [{}]}, {"a": [{"b": 1}, {"b": 2}]}, {"a": [{"b": True}]})[1] == {"a": [{"b": 1}, {"b": 2}]}


def test_the_second_gate_accepts_and_refuses_the_same_endpoint_unknowns():
    unknown = real_shape("create")[1]
    unknown = of_type(unknown["resource_changes"], PG_ENDPOINT)["change"]["after_unknown"]
    known = g.plan_targets.known_inputs
    assert known(unknown, assigned_outputs=True, derived=frozenset({g.CONNECTION_ID}))
    assert not known(unknown, assigned_outputs=True)
    assert not known(unknown, derived=frozenset({g.CONNECTION_ID}))


@pytest.mark.parametrize("kind,created,later,accepted", [
    (PG_KIND, None, "2", True),
    (PG_KIND, "1", "2", False),          # a zone we chose must not change
    (PG_ENDPOINT, None, "2", False),     # only the server's zone is Azure's to pick
])
def test_an_unlock_ignores_only_a_server_zone_that_azure_chose(kind, created, later, accepted):
    s, plan, owned = real_shape("unlock")
    first = real_shape("create")[1]
    of_type(first["resource_changes"], kind)["change"]["after"]["zone"] = created
    change = of_type(plan["resource_changes"], kind)["change"]
    change["before"]["zone"] = change["after"]["zone"] = later
    if accepted:
        g.validate_plan("unlock", plan, s, owned, first)
    else:
        with pytest.raises(ValueError, match="different desired configuration"):
            g.validate_plan("unlock", plan, s, owned, first)


def test_an_unlock_refuses_any_other_server_difference():
    s, plan, owned = real_shape("unlock")
    first = real_shape("create")[1]
    of_type(first["resource_changes"], PG_KIND)["change"]["after"]["public_network_access_enabled"] = False
    change = of_type(plan["resource_changes"], PG_KIND)["change"]
    change["before"]["public_network_access_enabled"] = change["after"]["public_network_access_enabled"] = True
    with pytest.raises(ValueError, match="different desired configuration"):
        g.validate_plan("unlock", plan, s, owned, first)


def test_a_real_postgresql_repair_passes_and_still_refuses_another_change():
    """The kit repairs the hand change before it unlocks, so a repair needs the same comparison rules."""
    def repair():
        s, plan, owned = real_shape("unlock")
        plan["variables"]["lock"] = {"value": "hold"}
        lock = of_type(plan["resource_changes"], "azurerm_management_lock")
        lock["change"].update(actions=["no-op"], after=lock["change"]["before"])
        plan["planned_values"]["root_module"]["resources"].append(
            {**{k: lock[k] for k in ("mode", "address", "provider_name", "type", "name")}, "values": lock["change"]["after"]})
        drift, = [r["change"] for r in plan["resource_changes"] if r["address"] == PG_DRIFT]
        drift.update(actions=["update"], before=dict(drift["after"], value="off"))
        return s, plan, owned
    s, plan, owned = repair()
    g.validate_plan("repair", plan, s, owned, real_shape("create")[1])
    server = of_type(plan["resource_changes"], PG_KIND)["change"]
    for side in ("before", "after"):
        server[side]["public_network_access_enabled"] = True
    with pytest.raises(ValueError, match="different desired configuration"):
        g.validate_plan("repair", plan, s, owned, real_shape("create")[1])


@pytest.mark.parametrize("zones", [[], ["/subscriptions/other/zone"], [PG_ZONE, "/subscriptions/other/zone"]])
def test_the_postgresql_endpoint_may_use_only_the_signed_dns_zone(zones):
    s, plan, _ = real_shape("create")
    of_type(plan["resource_changes"], PG_ENDPOINT)["change"]["after"]["private_dns_zone_group"][0]["private_dns_zone_ids"] = zones
    with pytest.raises(ValueError):
        g.validate_plan("create", plan, s, {})


@pytest.mark.parametrize("kind,field", [
    (PG_KIND, "authentication"), (PG_KIND, "delegated_subnet_id"), (PG_KIND, "create_mode"), (PG_KIND, "customer_managed_key"),
    (g.DIAGNOSTIC, "storage_account_id"), (g.DIAGNOSTIC, "eventhub_authorization_rule_id"), (g.DIAGNOSTIC, "partner_solution_id"),
])
def test_a_security_input_or_log_destination_may_not_be_unknown(kind, field):
    s, plan, _ = real_shape("create")
    of_type(plan["resource_changes"], kind)["change"]["after_unknown"][field] = True
    with pytest.raises(ValueError):
        g.validate_plan("create", plan, s, {})


@pytest.mark.parametrize("kind", list(g.PG_SERVER_INPUT))
def test_a_missing_server_id_must_be_marked_unknown(kind):
    s, plan, _ = real_shape("create")
    unknown = of_type(plan["resource_changes"], kind)["change"]["after_unknown"]
    if kind == PG_ENDPOINT:
        unknown, = unknown["private_service_connection"]
    unknown.pop(g.PG_SERVER_INPUT[kind])
    with pytest.raises((ValueError, KeyError)):
        g.validate_plan("create", plan, s, {})


def test_a_child_must_be_in_the_same_module_as_the_server():
    s, plan, _ = real_shape("create")
    old = "azurerm_management_lock.this"
    new = "module.other." + old
    s["targets"][new] = s["targets"].pop(old)
    of_type(plan["resource_changes"], "azurerm_management_lock")["address"] = new
    plan["configuration"]["root_module"]["module_calls"] = {"other": {"module": {"resources": [
        {"mode": "managed", "address": old, "expressions": {"scope": PG_SELF}}]}}}
    with pytest.raises(ValueError):
        g.postgresql_allowances(plan, s)


def test_only_a_create_plan_may_leave_the_server_id_unknown():
    s, plan, _ = real_shape("create")
    assert g.create_allowances("create", plan, s)[1]
    assert g.create_allowances("retry", plan, s) == (set(), {})


def test_the_second_gate_accepts_the_real_postgresql_plan_only_with_the_proven_list(tmp_path, monkeypatch):
    s, plan, _ = real_shape("create")
    snapshot = tmp_path / "plan.json"
    snapshot.write_bytes(g.canonical(plan))
    monkeypatch.setattr(g.plan_targets, "policy_contract", lambda *_: ("postgresql", ["GR-001"], {}, []))
    monkeypatch.setattr(g.plan_targets, "_opa", lambda *_: None)
    monkeypatch.setattr(g.plan_targets, "_checkov", lambda *_: [])
    _, derived = g.create_allowances("create", plan, s)
    def run(**extra):
        return g.plan_targets.evaluate(s["service"], plan, snapshot, s["targets"], "checkov", **extra)
    assert run(derived_by_address=derived) == ["GR-001"]
    with pytest.raises(ValueError):
        run()


@pytest.mark.parametrize("service,allowed", [("postgresql-flexible-server", True), ("container-registry", True),
                                             ("key-vault", False), ("azure-kubernetes-service", False)])
def test_only_two_kits_may_have_unknown_endpoint_outputs(service, allowed):
    assert g.plan_targets.endpoint_outputs(service, PG_ENDPOINT) is allowed
    assert not g.plan_targets.endpoint_outputs(service, PG_KIND)
