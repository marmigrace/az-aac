"""Check the isolated Microsoft Foundry example plan against an independent owner scope."""

import argparse
import re
import sys
from pathlib import Path

from check_guardrail_evidence import read_packet

ACCOUNT = "azurerm_cognitive_account.this"
PROJECT = "azurerm_cognitive_account_project.this"
DEPLOYMENT = "azurerm_cognitive_deployment.this[0]"
IDENTITY = [{"type": "SystemAssigned", "identity_ids": []}]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fields(record, patterns):
    require(isinstance(record, dict) and record.keys() == patterns.keys(), "unexpected scope fields")
    for key, pattern in patterns.items():
        if pattern:
            value = record[key]
            require(isinstance(value, str) and re.fullmatch(pattern, value), f"invalid scope field {key}")


def approved_settings(scope):
    fields(scope, {
        "name": r"[a-z][a-z0-9-]{1,61}[a-z0-9]", "location": r"[a-z][a-z0-9]+",
        "resource_group_name": r"[A-Za-z0-9_-]{1,90}", "project_name": r"[A-Za-z0-9][A-Za-z0-9_-]{1,63}",
        "model": None,
    })
    require("--" not in scope["name"], "invalid account name")
    expected = {
        ACCOUNT: {
            "name": scope["name"], "resource_group_name": scope["resource_group_name"],
            "location": scope["location"], "kind": "AIServices", "project_management_enabled": True,
            "local_auth_enabled": False, "public_network_access_enabled": False, "identity": IDENTITY,
            "network_acls": [{"default_action": "Deny", "bypass": "None",
                              "ip_rules": [], "virtual_network_rules": []}],
        },
        PROJECT: {"name": scope["project_name"], "location": scope["location"], "identity": IDENTITY},
    }
    model = scope["model"]
    if model is not None:
        token = r"[A-Za-z0-9][A-Za-z0-9._-]*"
        fields(model, {"name": token, "version": token, "rai_policy_name": token, "max_capacity": None,
                       "deployment_name": r"[A-Za-z0-9][A-Za-z0-9_-]{0,62}"})
        require(model["version"].lower() not in {"latest", "default"}, "pin an exact model version")
        maximum = model["max_capacity"]
        require(type(maximum) is int and maximum > 0, "invalid approved capacity ceiling")
        expected[DEPLOYMENT] = {
            "name": model["deployment_name"], "version_upgrade_option": "NoAutoUpgrade",
            "rai_policy_name": model["rai_policy_name"],
            "model": [{"format": "OpenAI", "name": model["name"], "version": model["version"]}],
            "sku": [{"name": "Standard", "capacity": range(1, maximum + 1)}],
        }
    return expected


def matches(actual, mask, expected):
    """Match only checked attributes. Terraform can leave generated values unknown."""
    if isinstance(expected, dict):
        if mask is False:
            mask = {}
        return (isinstance(actual, dict) and isinstance(mask, dict)
                and all(matches(actual.get(k), mask.get(k, False), v) for k, v in expected.items()))
    if isinstance(expected, list):
        if not expected:
            # Terraform represents omitted optional sets as null or [] with a known mask.
            return (actual is None or actual == []) and (mask is False or mask == [])
        if mask is False:
            mask = [False]
        return (isinstance(actual, list) and isinstance(mask, list) and len(actual) == len(mask) == 1
                and matches(actual[0], mask[0], expected[0]))
    if isinstance(expected, range):
        return mask is False and type(actual) is int and actual in expected
    return mask is False and type(actual) is type(expected) and actual == expected


def bound_to_account(plan, account, child, address):
    parent_id = account["after"].get("id")
    child_id = child["after"].get("cognitive_account_id")
    if account["after_unknown"].get("id", False) is False:
        return (isinstance(parent_id, str) and bool(parent_id.strip()) and parent_id == child_id
                and child["after_unknown"].get("cognitive_account_id", False) is False)
    # IDs are computed at creation. Require the example's direct reference in the plan configuration.
    if (account["actions"] != ["create"] or child["actions"] != ["create"]
            or account["after_unknown"]["id"] is not True or parent_id is not None
            or child["after_unknown"].get("cognitive_account_id") is not True or child_id is not None):
        return False
    resources = plan["configuration"]["root_module"]["module_calls"]["this"]["module"]["resources"]
    entries = [r for r in resources if r["address"] == address.removesuffix("[0]")]
    if len(entries) != 1:
        return False
    refs = entries[0]["expressions"]["cognitive_account_id"]["references"]
    return refs in ([ACCOUNT + ".id"], [ACCOUNT + ".id", ACCOUNT], [ACCOUNT, ACCOUNT + ".id"])


def check(plan, scope):
    """AI-GR-001/003/004/005 cover declarations only. Never authorise deployment."""
    expected = approved_settings(scope)
    try:
        require(plan["format_version"] == "1.2" and plan["complete"] is True
                and plan["errored"] is False and plan.get("deferred_changes", []) == []
                and plan.get("action_invocations", []) == [],
                "supply a complete, successful Terraform plan")
        rows = plan["resource_changes"]
        require(isinstance(rows, list) and len(rows) == len(expected), "unexpected resource inventory")
        changes = {}
        for row in rows:
            address = row["address"].removeprefix("module.this.")
            require(row["address"] == "module.this." + address and address in expected
                    and address not in changes and row["mode"] == "managed"
                    and row["type"] == address.split(".")[0]
                    and row["provider_name"] == "registry.terraform.io/hashicorp/azurerm",
                    "unexpected Foundry resource")
            change = row["change"]
            require(change["actions"] in (["create"], ["update"], ["no-op"])
                    and not any(k in row for k in ("deposed", "previous_address"))
                    and not any(k in change for k in ("importing", "generated_config"))
                    and change.get("replace_paths", []) == [], "unsupported plan action")
            require(isinstance(change["after_unknown"], dict)
                    and matches(change["after"], change["after_unknown"], expected[address]),
                    f"{address} has unknown or unapproved settings")
            changes[address] = change
        for address in expected.keys() - {ACCOUNT}:
            require(bound_to_account(plan, changes[ACCOUNT], changes[address], address),
                    f"{address} has an unverified account reference")
    except (AttributeError, TypeError, KeyError, IndexError) as exc:
        raise ValueError("incomplete or malformed plan") from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("scope", type=Path)
    args = parser.parse_args(argv)
    try:
        plan, scope = (read_packet(path.read_text(encoding="utf-8")) for path in (args.plan, args.scope))
    except (OSError, ValueError, RecursionError):
        print("BLOCKED: unreadable or invalid input", file=sys.stderr)
        return 1
    try:
        check(plan, scope)
    except ValueError as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 1
    print("Foundry declarations match the supplied scope. Runtime verification remains outstanding.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
