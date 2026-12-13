"""Synthetic Foundry plans exercise the declaration check without Azure access."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_ai_deployment as gate  # noqa: E402


@pytest.fixture
def inputs():
    scope = {
        "name": "sample-test-001", "location": "exampleregion",
        "resource_group_name": "rg-sample-test-001", "project_name": "consumer",
        "model": {"deployment_name": "limited", "name": "example-model", "version": "v1",
                  "rai_policy_name": "reviewed", "max_capacity": 2},
    }
    account = {
        "name": "sample-test-001", "location": "exampleregion", "kind": "AIServices",
        "resource_group_name": "rg-sample-test-001", "project_management_enabled": True,
        "public_network_access_enabled": False, "local_auth_enabled": False,
        "identity": [{"type": "SystemAssigned"}],
        "network_acls": [{"default_action": "Deny", "bypass": "None"}],
    }
    project = {"name": "consumer", "location": "exampleregion", "identity": [{"type": "SystemAssigned"}]}
    model = {
        "name": "limited", "version_upgrade_option": "NoAutoUpgrade", "rai_policy_name": "reviewed",
        "model": [{"format": "OpenAI", "name": "example-model", "version": "v1"}],
        "sku": [{"name": "Standard", "capacity": 1}],
    }
    config, changes = [], []
    for kind, state in [("account", account), ("account_project", project), ("deployment", model)]:
        resource_type = f"azurerm_cognitive_{kind}"
        address = f"{resource_type}.this"
        expressions = {}
        unknown = {"id": True}
        if kind != "account":
            unknown["cognitive_account_id"] = True
            expressions["cognitive_account_id"] = {"references": [
                "azurerm_cognitive_account.this.id", "azurerm_cognitive_account.this",
            ]}
        else:
            unknown["identity"] = [{"principal_id": True}]
        config.append({"address": address, "expressions": expressions})
        changes.append({
            "address": "module.this." + address + ("[0]" if kind == "deployment" else ""),
            "type": resource_type, "mode": "managed",
            "provider_name": "registry.terraform.io/hashicorp/azurerm",
            "change": {"actions": ["create"], "after": state, "after_unknown": unknown},
        })
    plan = {
        "format_version": "1.2", "complete": True, "errored": False,
        "configuration": {"root_module": {"module_calls": {"this": {"module": {"resources": config}}}}},
        "resource_changes": changes,
    }
    return plan, scope


def test_explicit_opt_in_and_no_model(inputs):
    plan, scope = inputs
    gate.check(plan, scope)
    plan["resource_changes"][2]["change"]["after"]["sku"][0]["capacity"] = 2
    gate.check(plan, scope)
    model = scope["model"]
    scope["model"] = None
    with pytest.raises(ValueError):
        gate.check(plan, scope)
    plan["resource_changes"].pop()
    gate.check(plan, scope)
    with pytest.raises(ValueError):
        gate.check(plan, {**scope, "model": model})


@pytest.mark.parametrize("value", [True, False, 0, -1, 3, 1.5, "1", None, {}])
def test_capacity_is_bounded(inputs, value):
    plan, scope = inputs
    plan["resource_changes"][2]["change"]["after"]["sku"][0]["capacity"] = value
    with pytest.raises(ValueError):
        gate.check(plan, scope)


@pytest.mark.parametrize("index,path,value", [
    (0, "local_auth_enabled", 0), (0, "public_network_access_enabled", True),
    (0, "identity.0.type", "None"), (0, "network_acls.0.bypass", "AzureServices"),
    (0, "network_acls.0.default_action", "Allow"), (0, "location", "other"),
    (0, "resource_group_name", "other"), (0, "kind", "OpenAI"), (0, "name", "other"),
    (0, "project_management_enabled", False), (1, "name", "other"),
    (1, "location", "other"), (1, "identity", []), (2, "name", "other"),
    (2, "version_upgrade_option", "OnceCurrentVersionExpired"),
    (2, "model.0.format", "other"), (2, "model.0.name", "other"),
    (2, "model.0.version", "v2"), (2, "rai_policy_name", "other"),
    (2, "sku.0.name", "GlobalStandard"), (2, "model", []), (2, "sku", [1, 2]),
])
def test_unsafe_and_missing_settings(inputs, index, path, value):
    plan, scope = inputs
    state = plan["resource_changes"][index]["change"]["after"]
    *parts, field = path.split(".")
    for part in parts:
        state = state[0] if part == "0" else state[part]
    state[field] = value
    with pytest.raises(ValueError):
        gate.check(plan, scope)
    del state[field]
    with pytest.raises(ValueError):
        gate.check(plan, scope)


@pytest.mark.parametrize("index,block,key", [
    (0, "network_acls", "ip_rules"), (0, "network_acls", "virtual_network_rules"),
    (0, "identity", "identity_ids"), (1, "identity", "identity_ids"),
])
def test_no_additional_grants_or_unknown_collections(inputs, index, block, key):
    plan, scope = inputs
    change = plan["resource_changes"][index]["change"]
    state = change["after"][block][0]
    mask = change["after_unknown"].setdefault(block, [{}])[0]
    if block == "identity":
        mask.update(principal_id=True, tenant_id=True)
    for state[key], mask[key] in [(None, False), ([], []), ([], False)]:
        gate.check(plan, scope)
    for state[key], mask[key] in [(["extra"], False), ({}, False), (None, True), ([], [True]), ([], 0)]:
        with pytest.raises(ValueError):
            gate.check(plan, scope)


@pytest.mark.parametrize("mask", [
    {"model": True}, {"model": [{"version": True}]}, {"model": []}, {"sku": [{"capacity": True}]},
    {"rai_policy_name": True}, {"version_upgrade_option": 0}, None,
])
def test_unknown_values(inputs, mask):
    plan, scope = inputs
    plan["resource_changes"][2]["change"]["after_unknown"] = mask
    with pytest.raises(ValueError):
        gate.check(plan, scope)


@pytest.mark.parametrize("change", [
    {"complete": False}, {"errored": True}, {"resource_changes": []}, {"configuration": {}},
    {"format_version": "2.0"}, {"deferred_changes": [1]}, {"action_invocations": [1]},
])
def test_unusable_plans(inputs, change):
    plan, scope = inputs
    with pytest.raises(ValueError):
        gate.check({**plan, **change}, scope)


@pytest.mark.parametrize("field", ["replace_paths", "generated_config", "importing"])
def test_rejects_replacement_and_import(inputs, field):
    plan, scope = inputs
    plan["resource_changes"][0]["change"][field] = ["unexpected"]
    with pytest.raises(ValueError):
        gate.check(plan, scope)


def test_wrong_inventory_or_unsafe_actions(inputs):
    plan, scope = inputs
    changes = plan["resource_changes"]
    for wrong in (changes[1:], changes + [changes[0]], changes + [{"mode": "data"}]):
        with pytest.raises(ValueError):
            gate.check({**plan, "resource_changes": wrong}, scope)
    for actions in (["delete"], ["delete", "create"], ["read"], []):
        changes[1]["change"]["actions"] = actions
        with pytest.raises(ValueError):
            gate.check(plan, scope)


def test_parent_reference_during_create_and_update(inputs):
    plan, scope = inputs
    config = plan["configuration"]["root_module"]["module_calls"]["this"]["module"]["resources"]
    config[2]["expressions"]["cognitive_account_id"]["references"] = ["var.other_id"]
    with pytest.raises(ValueError):
        gate.check(plan, scope)
    for index, entry in enumerate(plan["resource_changes"]):
        change = entry["change"]
        change.update(actions=["update"], after_unknown={})
        change["after"]["cognitive_account_id" if index else "id"] = "synthetic-account"
    gate.check(plan, scope)
    change["after"]["cognitive_account_id"] = "wrong-account"
    with pytest.raises(ValueError):
        gate.check(plan, scope)


@pytest.mark.parametrize("field,bad", [
    ("name", "*"), ("version", "latest"), ("version", ""), ("rai_policy_name", " "),
    ("max_capacity", True), ("max_capacity", 0), ("max_capacity", 1.5), ("extra", 3),
])
def test_unsafe_review_scope(inputs, field, bad):
    plan, scope = inputs
    scope["model"][field] = bad
    if field in {"version", "name"}:
        plan["resource_changes"][2]["change"]["after"]["model"][0][field] = bad
    with pytest.raises(ValueError):
        gate.check(plan, scope)


def test_cli_and_no_echo_of_private_input(inputs, tmp_path, capsys):
    args = [tmp_path / "plan", tmp_path / "scope"]
    for path, data in zip(args, inputs):
        path.write_text(json.dumps(data))
    assert gate.main(list(map(str, args))) == 0
    for invalid in ['{"private-marker":1,"private-marker":2}', 'private-marker', '[]']:
        args[1].write_text(invalid)
        assert gate.main(list(map(str, args))) == 1
        assert "private-marker" not in capsys.readouterr().err
