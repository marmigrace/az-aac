"""One-use, offline decision immediately before each saved-plan apply.

The protected operator supplies AAC_PLAN_SCOPE (a private absolute JSON path)
and its independently reviewed AAC_PLAN_SCOPE_SHA256. No approval is inferred
from a plan, state, tag, demonstration exception or earlier decision. Missing
inputs hold the run. See the synthetic scope in test_plan_decision.py. Optional
AAC_PLAN_EVIDENCE and AAC_PLAN_ARCHIVES point to the separate review material
used by dependency_inventory.py. A matching digest alone cannot clear gaps.

The scope's accepted_gaps must equal the report's gaps, name for name. Accepted
gaps mean unverified code runs on the operator's machine, including module code.
Acceptance cannot cover the provider platforms in the kit's Terraform root.
plan_scope_template.py lists the gaps for review. It accepts none of them.

A create plan for a kit listed in HELPERS may also hold that kit's fixed helper resources
(exact addresses, types, providers and inputs, none missing, none extra). For the
Log Analytics kit this includes the sharedKeys action, so the workspace keys are held in the
run's private state. A create-time lock may have an unknown parent_id only when its
configuration references the primary resource created in the same plan.

A PostgreSQL create plan may leave the server's ID unknown in one named input of each child
(PG_SERVER_INPUT), only when its configuration refers straight to the server created in the same
plan and the child's signed ID sits on that server. Repair and unlock plans are compared with the create
plan after dropping only the values the create plan marked unknown, and the server's zone when
the create plan left it empty.

After apply, those helpers in state or in a repair, unlock or destroy plan are not targets. Each
is accepted only at its fixed address, with its fixed inputs tied to the signed primary ID, and in
a saved plan only if state and the original create plan hold it too. Proof steps need all of them.
"""
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import time

from dependency_inventory import canonical, sha256, unique
import plan_targets

ROOT = Path(__file__).resolve().parents[1]
FILES = {"create": {"plan"}, "retry": {"apply-retry"}, "repair": {"fix"}, "unlock": {"unlock"},
         "destroy": {"destroy", "destroy-unlocked"}, "destroy-retry": {"destroy-retry"}}
CLEANUP = {"unlock", "destroy", "destroy-retry"}
MAX_SCOPE_SECONDS = 24 * 60 * 60
DIAGNOSTIC = "azurerm_monitor_diagnostic_setting"
PG_ADMINISTRATOR = "azurerm_postgresql_flexible_server_active_directory_administrator"
LOCKED = {"managed-identity", "event-hubs", "key-vault", "log-analytics-workspace", "postgresql-flexible-server"}
# The resource a lock protects. It is the drift target unless the kit changes a
# setting of the resource, as the PostgreSQL kit changes a server configuration.
LOCK_PRIMARY = {"postgresql-flexible-server": "azurerm_postgresql_flexible_server"}
REGISTRY = "azurerm_container_registry"
PRIVATE_ENDPOINT = "azurerm_private_endpoint"
CONNECTION_ID = plan_targets.CONNECTION_ID
# The one input of each PostgreSQL child that holds the server's ID, which Azure assigns at create.
PG_SERVER_INPUT = {"azurerm_management_lock": "scope", "azurerm_monitor_diagnostic_setting": "target_resource_id",
                   "azurerm_postgresql_flexible_server_configuration": "server_id", PRIVATE_ENDPOINT: CONNECTION_ID}
PRECHECKS = {"preflight", "prepare", "before-proof", "before-drift", "delete-member", "delete-empty-group"}
# Only the change made by each kit may be reversed. The exact instance is
# separately pinned, including its module path and index.
DRIFT = {
    "container-registry": ("azurerm_container_registry", "anonymous_pull_enabled", True, False),
    "event-hubs": ("azurerm_eventhub_namespace", "local_authentication_enabled", True, False),
    "managed-identity": ("azurerm_user_assigned_identity", "tags.owner", "drifted", "test"),
    "postgresql-flexible-server": ("azurerm_postgresql_flexible_server_configuration", "value", "off", "on"),
    "hub-spoke-platform": ("azurerm_virtual_network_peering", "allow_forwarded_traffic", True, False),
    "virtual-network": ("microsoft.network/virtualnetworks/subnets", "body.properties.defaultOutboundAccess", True, False),
    "key-vault": ("microsoft.keyvault/vaults", "body.properties.networkAcls.bypass", "AzureServices", "None"),
    "log-analytics-workspace": ("microsoft.operationalinsights/workspaces", "body.properties.features.disableLocalAuth", False, True),
    "kubernetes-service": ("microsoft.containerservice/managedclusters", "body.properties.autoUpgradeProfile.upgradeChannel", "none", "stable"),
}


def require(condition, message="unverified scope"):
    if not condition:
        raise ValueError(message)


def parse(data):
    result = json.loads(data, object_pairs_hook=unique)
    canonical(result)  # reject non-finite values
    return result


def run(*args):
    result = subprocess.run(args, capture_output=True, stdin=subprocess.DEVNULL)
    require(result.returncode == 0, "command failed")
    return result.stdout


def file_hash(path):
    require(path.is_file() and not path.is_symlink())
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def acr_layout(s):
    """Derive the only companion IDs permitted for the disposable registry."""
    if s["service"] != "container-registry":
        return None
    endpoints = [t for t in s["targets"].values() if t["type"] == PRIVATE_ENDPOINT]
    if not endpoints:
        return None
    endpoint, = endpoints
    registry = s["targets"][s["drift_address"]]
    m = re.fullmatch(r"rg-aactest-acr-test-([a-z0-9]+)-([0-9]{3})", s["group"])
    require(m and len(s["targets"]) == 2 and registry["type"] == REGISTRY)
    code, suffix = m.groups()
    token = f"{code}-{suffix}"
    group = registry["id"].split("/providers/", 1)[0]
    network = f"{group}/providers/Microsoft.Network"
    registry_name = f"craactesttest{code}{suffix}"
    endpoint_name = f"pep-{registry_name}"
    vnet_name = f"vnet-aactest-acr-test-{token}"
    require(registry["id"] == f"{group}/providers/Microsoft.ContainerRegistry/registries/{registry_name}")
    require(endpoint["id"] == f"{network}/privateEndpoints/{endpoint_name}")
    vnet = f"{network}/virtualNetworks/{vnet_name}"
    zone = f"{network}/privateDnsZones/privatelink.azurecr.io"
    return {"registry": registry["id"], "endpoint": endpoint["id"],
            "nic": f"{network}/networkInterfaces/nic-{registry_name}", "vnet": vnet,
            "subnet": f"{vnet}/subnets/snet-aactest-acr-test-{token}",
            "zone": zone, "link": f"{zone}/virtualNetworkLinks/link-{vnet_name}"}


def authority(work, service, group, sub, revision):
    path = Path(os.environ["AAC_PLAN_SCOPE"])
    require(path.is_absolute() and path == path.resolve() and not path.is_relative_to(ROOT)
            and not path.is_relative_to(work) and path.is_file())
    data = path.read_bytes()
    require(sha256(data) == os.environ["AAC_PLAN_SCOPE_SHA256"])
    s = parse(data)
    require(set(s) == {"service", "group", "revision", "subscription_sha256", "inventory_sha256",
                       "accepted_gaps", "approved_by", "change", "expires", "operations", "targets", "temporary_ids",
                       "drift_address", "prerequisites"})
    require(service in DRIFT and s["service"] == service and s["group"] == group and s["revision"] == revision)
    require(sub and s["subscription_sha256"] == sha256(sub.encode()))
    require(all(isinstance(s[k], str) and s[k].strip() for k in ("approved_by", "change")))
    now = time.time()
    require(type(s["expires"]) is int and now < s["expires"] <= now + MAX_SCOPE_SECONDS, "expired or unbounded authority")
    for field in ("temporary_ids", "prerequisites", "operations"):
        require(type(s[field]) is list and len(set(s[field])) == len(s[field]))
    ops = set(s["operations"])
    require(ops <= FILES.keys() | {"group-cleanup", "delete-group", "delete-registry", "drift-test", "delete-probe",
                                 "acr-private-endpoint"})
    require(isinstance(s["targets"], dict) and s["drift_address"] in s["targets"])
    ids = [t["id"] for t in s["targets"].values()] + s["prerequisites"]
    acr = acr_layout(s)
    if service == "container-registry":
        require((os.environ.get("AAC_ACR_PRIVATE_ENDPOINT", "0") == "1") == bool(acr),
                "registry mode and signed targets differ")
    require(("acr-private-endpoint" in ops) == bool(acr))
    if acr:
        require(set(s["prerequisites"]) == {acr[key] for key in ("vnet", "subnet", "zone", "link")})
        ids.append(acr["nic"])
    prefix = f"/subscriptions/{sub}/resourceGroups/{group}/providers/"
    require(len(ids) == len(set(i.lower() for i in ids)) and set(ids) == set(s["temporary_ids"]))
    # azurerm names a diagnostic setting "<resource ID>|<name>". No other ID holds a "|".
    diagnostic = {t["id"]: t["name"] for t in s["targets"].values() if t["type"] == DIAGNOSTIC}
    for i in ids:
        path = i
        if i in diagnostic:
            path, separator, name = i.rpartition("|")
            require(separator and name == diagnostic[i] and re.fullmatch(r"[a-zA-Z0-9_.-]+", name))
        require(path.lower().startswith(prefix.lower()) and re.fullmatch(r"[a-zA-Z0-9_./-]+", path)
                and not {"..", ".", ""}.intersection(path[1:].split("/")))
    for target in s["targets"].values():
        separator = "|" if target["type"] == DIAGNOSTIC else "/"
        require(target["name"] and target["id"].split(separator)[-1].lower() == target["name"].lower())
    return s


def mandatory(s, keep):
    required = {"create", "repair", "drift-test", "group-cleanup"}
    required.add("delete-registry" if s["service"] == "container-registry" else "destroy")
    if s["service"] in LOCKED:
        required.update({"unlock", "delete-probe"})
        require(any(lock(t) for t in s["targets"].values()))
    if not keep:
        required.add("delete-group")
    require(required <= set(s["operations"]), "incomplete lifecycle authority")
    require(kind(s["targets"][s["drift_address"]]) == DRIFT[s["service"]][0])


def inventory_command():
    command = [sys.executable, str(ROOT / "scripts/dependency_inventory.py")]
    for variable, flag in (("AAC_PLAN_EVIDENCE", "--evidence"), ("AAC_PLAN_ARCHIVES", "--archives")):
        if variable in os.environ:
            path = Path(os.environ[variable])
            require(path.is_absolute() and path == path.resolve() and not path.is_relative_to(ROOT))
            command.extend([flag, str(path)])
    return command


def kit_code(service):
    """The Terraform a kit runs: its root, then each module it copies. Read from its own harness file."""
    require(service in DRIFT)
    text = (ROOT / "infra/tests/azure" / service / "service.sh").read_text(encoding="utf-8")

    code = "\n".join(line for line in text.splitlines() if not line.lstrip().startswith("#"))

    def setting(name, pattern):
        lines = re.findall(rf"^SVC_{name}=(.*)$", text, re.M)
        # Any other mention, such as an indented or exported setting, holds. Never fall back to a default.
        require(len(lines) <= 1 and len(re.findall(rf"\bSVC_{name}\b", code)) == len(lines))
        if not lines:
            return ""
        match = re.fullmatch(pattern, lines[0].strip())
        require(match)
        return match[1]

    module = r"[a-z0-9-]+/[a-z0-9-]+"
    source = setting("TF_SOURCE", r"((?:examples|environments)/[a-z0-9-]+)") or "examples/" + service
    names = [setting("MODULE", "(" + module + ")")]
    names += setting("EXTRA_MODULES", rf'"?((?:{module})(?: {module})*)"?').split()
    require(names[0] and len(set(names)) == len(names))
    return "infra/terraform/" + source, ["infra/terraform/modules/" + name for name in names]


def unverified(data, service):
    """Name the kit root's unverified providers. Accepting a gap cannot cover them."""
    root, _ = kit_code(service)
    rows = [r for r in data["terraform"]["roots"] if r["path"] == root]
    missing = [] if len(rows) == 1 and rows[0]["providers"] else [root + ": no single root with providers"]
    missing += [f"{root}: {p['source']}@{p['version']} platforms" for r in rows for p in r["providers"]
                if set(p["platforms"].values()) != {"matched"}]
    return missing


def inventory(expected, accepted, service):
    require(isinstance(expected, str) and re.fullmatch("[0-9a-f]{64}", expected))
    require(service in DRIFT and isinstance(accepted, list), "unknown kit or no accepted list")
    command = inventory_command() + ["--expect-sha256", expected]
    result = subprocess.run(command, capture_output=True, stdin=subprocess.DEVNULL)
    data = parse(result.stdout)
    require(sha256(result.stdout) == expected and data["schema"] == "az-aac/dependency-inventory/v1"
            and data["errors"] == [] and data["inputs"], "inventory incomplete")
    # Exact names in report order. A new, changed or removed gap holds.
    require(data["gaps"] == accepted, "unaccepted inventory gaps")
    state = ("incomplete", 2) if accepted else ("complete", 0)
    require((data["status"], result.returncode) == state, "inventory incomplete")
    require(not unverified(data, service), "unverified kit providers")
    inputs = data["inputs"]
    require(isinstance(inputs, dict) and all(
        path.strip() and not Path(path).is_absolute() and not {"", ".", ".."}.intersection(path.split("/"))
        and isinstance(digest, str) and re.fullmatch("[0-9a-f]{64}", digest)
        for path, digest in inputs.items()), "invalid inventory inputs")
    return expected


def walk(module, parent=""):
    """Use only real module levels. Do not search arbitrary nested values."""
    for r in module.get("resources", []):
        require(r["mode"] in ("managed", "data"))
        if r["mode"] == "managed":
            require(r["address"].startswith(parent + r["type"] + "." + r["name"]))
            yield r
    for child in module.get("child_modules", []):
        require(child["address"].startswith(parent + "module."))
        yield from walk(child, child["address"] + ".")


def managed(module):
    result = {}
    for r in walk(module):
        address = r["address"]
        require(address not in result)
        result[address] = r
    return result


def kind(t):
    return t["arm_type"].partition("@")[0].lower() if t["type"].startswith("azapi_") else t["type"]


def lock(t):
    return kind(t) in ("azurerm_management_lock", "microsoft.authorization/locks")


def recomputed_output(t, unknown, after):
    """An azapi update re-reads the response, so Terraform marks the top-level output unknown and omits it
    from the planned values. Only that one field may be unknown, and only for an azapi resource."""
    return t["type"].startswith("azapi_") and unknown.get("output") is True and "output" not in after


def assert_repair(service, address, t, before, after, ignore_output=False):
    target, path, old, new = DRIFT[service]
    require(kind(t) == target)
    if service == "postgresql-flexible-server":
        require(t["name"] == "require_secure_transport")
    if service == "hub-spoke-platform":
        require(address.endswith('azurerm_virtual_network_peering.hub_to_spoke["spoke1"]'))
    restored = parse(canonical(before))
    if ignore_output:
        require("output" in restored)
        del restored["output"]
    field = restored
    *parts, key = path.split(".")
    for part in parts:
        field = field[part]
    require(canonical(field[key]) == canonical(old))
    field[key] = new
    require(canonical(restored) == canonical(after), "unexpected drift change")


def primary_id(s):
    wanted = LOCK_PRIMARY.get(s["service"])
    if wanted is None:
        return s["targets"][s["drift_address"]]["id"]
    primary, = [t["id"] for t in s["targets"].values() if kind(t) == wanted]
    return primary


def approved_lock(s, t, values, parent_derived=False):
    primary = primary_id(s)
    if t["type"] == "azurerm_management_lock":
        require((values.get("scope") == primary or (parent_derived and values.get("scope") is None))
                and values.get("lock_level") == "CanNotDelete")
    else:
        # parent_derived: create_allowances proved the parent is the primary created in this plan.
        require((values.get("parent_id") == primary or (parent_derived and values.get("parent_id") is None))
                and values["body"]["properties"].get("level") == "CanNotDelete")
    require(t["id"].lower() == (primary + "/providers/Microsoft.Authorization/locks/" + t["name"]).lower())


def azure_name(t, values):
    """The last segment of the Azure ID. An administrator has no name argument, only its object ID."""
    return values["object_id"] if t["type"] == PG_ADMINISTRATOR else values["name"]


def scoped_values(s, t, after, unknown, derived=frozenset()):
    if CONNECTION_ID in derived:
        flags, = unknown["private_service_connection"]
        connection, = after["private_service_connection"]
        require(flags.get(CONNECTION_ID) is True and connection.get(CONNECTION_ID) is None)
    require(plan_targets.known_inputs(unknown, assigned_outputs=plan_targets.endpoint_outputs(s["service"], t["type"]),
                                      derived=derived))
    require(azure_name(t, after) == t["name"] and after.get("id") in (None, t["id"]))
    ids = {target["id"] for target in s["targets"].values()}
    if "parent_id" in derived and after.get("parent_id") is None:
        require(lock(t) and unknown.get("parent_id") is True)
    if lock(t):
        approved_lock(s, t, after, bool({"parent_id", "scope"} & derived))
    if t["type"].startswith("azapi_"):
        require(after["type"] == t["arm_type"])
        if t["type"] == "azapi_update_resource":
            require(after["resource_id"] == t["id"])
        else:
            parent = after.get("parent_id")
            group = t["id"].split("/providers/", 1)[0]
            if parent is None and "parent_id" in derived:
                return  # approved_lock already tied the lock's own ID to the primary.
            require((parent == group or parent in ids) and t["id"].startswith(parent + "/"))
        return
    parents = {"azurerm_management_lock": "scope", "azurerm_federated_identity_credential": "parent_id",
               "azurerm_monitor_diagnostic_setting": "target_resource_id", "azurerm_eventhub": "namespace_id",
               "azurerm_postgresql_flexible_server_configuration": "server_id"}
    if t["type"] in parents:
        field = parents[t["type"]]
        parent = after.get(field)
        if field in derived:
            # postgresql_allowances proved the reference. The signed ID below must sit on that server.
            require(parent is None and unknown.get(field) is True)
            parent = primary_id(s)
        if t["type"] == DIAGNOSTIC:
            require(parent in ids and t["id"] == parent + "|" + t["name"])
        else:
            require(parent in ids and t["id"].startswith(parent + "/"))
    else:
        require(after.get("resource_group_name") == s["group"])
    if "resource_group_name" in after:
        require(after["resource_group_name"] == s["group"])
    if t["type"] == PG_ADMINISTRATOR:
        primary = primary_id(s)
        require(after["server_name"] == primary.rsplit("/", 1)[-1] and
                t["id"].lower() == (primary + "/administrators/" + t["name"]).lower())
    if t["type"] == "azurerm_virtual_network_peering":
        require(after["remote_virtual_network_id"] in ids and
                t["id"].rsplit("/", 2)[0] in ids and after["virtual_network_name"] == t["id"].split("/")[-3])
    if t["type"] == "azurerm_private_endpoint":
        connection, = after["private_service_connection"]
        target = primary_id(s) if CONNECTION_ID in derived else connection[CONNECTION_ID]
        require(target in ids and after["subnet_id"] in s["temporary_ids"])
        if s["service"] == "postgresql-flexible-server":
            # The subnet is checked above. The endpoint writes a record into its zone, so the zone must be signed too.
            zones, = after["private_dns_zone_group"]
            require(target == primary_id(s) and zones["private_dns_zone_ids"]
                    and set(zones["private_dns_zone_ids"]) <= set(s["temporary_ids"]))
        acr = acr_layout(s)
        if acr:
            zone, = after["private_dns_zone_group"]
            tags = after["tags"]
            require(connection["private_connection_resource_id"] == acr["registry"]
                    and connection["subresource_names"] == ["registry"]
                    and connection["is_manual_connection"] is True
                    and connection.get("request_message") == "Review the disposable registry private endpoint."
                    and after["subnet_id"] == acr["subnet"]
                    and after["custom_network_interface_name"] == acr["nic"].rsplit("/", 1)[1]
                    and zone["name"] == "default" and zone["private_dns_zone_ids"] == [acr["zone"]]
                    and all(isinstance(tags.get(k), str) and tags[k].strip()
                            for k in ("cost_centre", "owner", "environment", "data_classification")))


# Fixed resources the module creates beside the targets. They have no Azure ID of their own, so
# they are not scope targets. Only a create plan may carry them, with exactly this set.
HELPERS = {
    "log-analytics-workspace": {
        "time_sleep.lock_removal[0]": ("time_sleep", "registry.terraform.io/hashicorp/time"),
        "time_sleep.wait_for_ampls_update": ("time_sleep", "registry.terraform.io/hashicorp/time"),
        "azapi_resource_action.shared_keys": ("azapi_resource_action", "registry.terraform.io/azure/azapi"),
    },
}
SELF_ID = ["azapi_resource.this.id", "azapi_resource.this"]
HELPER_INPUTS = {
    "time_sleep": {"create_duration", "destroy_duration"},
    "azapi_resource_action": {"action", "method", "type", "when", "sensitive_response_export_values"},
}
# Unknown-flag names per helper type. The export lists must be fully known; triggers (the lock
# sleep carries the workspace id) may only be {"workspace_id": True}; every other flag must be True.
HELPER_UNKNOWN = {
    "time_sleep": {"id", "triggers"},
    "azapi_resource_action": {"id", "exist", "output", "resource_id", "sensitive_output",
                              "response_export_values", "sensitive_response_export_values"},
}
KNOWN_LISTS = {"response_export_values", "sensitive_response_export_values"}


def config_expressions(module, prefix=""):
    """Expressions by full address, from real module levels only."""
    for r in module.get("resources", []):
        if r.get("mode") == "managed":
            yield prefix + r["address"], r.get("expressions", {})
    for name, call in module.get("module_calls", {}).items():
        yield from config_expressions(call["module"], prefix + "module." + name + ".")


def primary_prefix(s):
    primary = s["drift_address"]
    require(re.fullmatch(r"(?:module\.[^.]+\.)*azapi_resource\.this", primary)
            and s["targets"][primary]["type"] == "azapi_resource")
    return primary[:-len("azapi_resource.this")]


def helper_set(s):
    if s["service"] not in HELPERS:
        return {}
    prefix = primary_prefix(s)
    return {prefix + suffix: spec for suffix, spec in HELPERS[s["service"]].items()}


def postgresql_allowances(plan, s):
    """{child address: the one input that may be unknown}, for children created with their server.
    The references prove a mention of the server and nothing more. As for the workspace lock below,
    the signed scope's revision pin and the file fingerprint fix the module code."""
    kind_, suffix = LOCK_PRIMARY[s["service"]], LOCK_PRIMARY[s["service"]] + ".this"
    primary, = [a for a, t in s["targets"].items() if t["type"] == kind_]
    require(re.fullmatch(r"(?:module\.[^.\[\]]+\.)*" + re.escape(suffix), primary))
    prefix, target = primary[:-len(suffix)], s["targets"][primary]
    change, = [r["change"] for r in plan["resource_changes"] if r["address"] == primary]
    after = change["after"]
    require(change["actions"] == ["create"] and after["name"] == target["name"]
            and after["resource_group_name"] == s["group"])
    expressions = dict(config_expressions(plan["configuration"]["root_module"]))
    derived = {}
    for r in plan["resource_changes"]:
        address, field = r["address"], PG_SERVER_INPUT.get(r["type"])
        if field is None or address not in s["targets"]:
            continue
        inputs, unknown = r["change"]["after"], r["change"]["after_unknown"]
        config = address.split("[")[0]
        expression = expressions.get(config, {})
        if field == CONNECTION_ID:
            inputs, = inputs["private_service_connection"]
            unknown, = unknown.get("private_service_connection") or [{}]
            expression, = expression.get("private_service_connection") or [{}]
        if inputs.get(field) is not None or not unknown.get(field):
            continue  # Known: scoped_values compares it with the signed ID as usual.
        require(config.startswith(prefix + r["type"] + ".")
                and expression.get(field, {}).get("references") == [suffix + ".id", suffix])
        derived[address] = frozenset({field})
    return derived


def create_allowances(op, plan, s):
    """Return (helper addresses, {lock address: frozenset of derived input names}). Both are empty unless the
    plan is a create for a kit with fixed helpers and every proof below holds."""
    if op == "create" and s["service"] == "postgresql-flexible-server":
        return set(), postgresql_allowances(plan, s)
    helpers = helper_set(s) if op == "create" else {}
    if not helpers:
        return set(), {}
    prefix, primary = primary_prefix(s), s["drift_address"]
    expressions = dict(config_expressions(plan["configuration"]["root_module"]))
    lock_config = prefix + "azapi_resource.lock"
    require(prefix + "azapi_resource_action.shared_keys" in expressions and primary in expressions)
    # Terraform's plan JSON keeps only the referenced names, not the expression text, so this proves
    # the expression mentions the primary and nothing more. The real control is the signed scope's
    # revision pin plus the Terraform file fingerprint in the baseline: they fix the module code.
    require(expressions[prefix + "azapi_resource_action.shared_keys"].get("resource_id", {}).get("references") == SELF_ID)
    derived_by_address = {}
    for address, t in s["targets"].items():
        if not (lock(t) and t["type"] == "azapi_resource"):
            continue
        require(address.split("[")[0] == lock_config)
        # Same limit as above: the references prove a mention of the primary, not how it is used.
        require(expressions.get(lock_config, {}).get("parent_id", {}).get("references") == SELF_ID)
        # The primary's ID is a function of known, pinned values, and the lock's ID is tied to it.
        changes = [r["change"] for r in plan["resource_changes"] if r["address"] == primary]
        require(len(changes) == 1)
        after, target = changes[0].get("after"), s["targets"][primary]
        require(changes[0].get("actions") == ["create"] and isinstance(after, dict)
                and after.get("parent_id") == target["id"].split("/providers/", 1)[0]
                and after.get("name") == target["name"] and after.get("type") == target["arm_type"])
        derived_by_address[address] = frozenset({"parent_id"})
    return set(helpers), derived_by_address


def helper_values(s, address, r, ch, afters):
    kind, provider = helper_set(s)[address]
    require(r["type"] == kind and r["provider_name"] == provider and ch["actions"] == ["create"]
            and ch["before"] is None)
    after, unknown = ch["after"], ch["after_unknown"]
    require(isinstance(after, dict) and isinstance(unknown, dict) and set(unknown) <= HELPER_UNKNOWN[kind])
    for name, flag in unknown.items():
        require(plan_targets.known(flag) if name in KNOWN_LISTS
                else flag == {"workspace_id": True} if name == "triggers" else flag is True)
    require(canonical(afters[address]["values"]) == canonical(after))
    # The real plan lists every provider attribute, most of them null, so an exact key set is not usable.
    set_inputs = {k: v for k, v in after.items() if v not in (None, [], {})}
    require(set(set_inputs) <= HELPER_INPUTS[kind])
    if kind == "time_sleep":
        require(all(v == "30s" for v in set_inputs.values()))
        require(not after.get("triggers"))
        return
    primary = s["targets"][s["drift_address"]]
    require(set_inputs.get("action") == "sharedKeys" and set_inputs.get("method") == "POST"
            and set_inputs.get("type") == primary["arm_type"] and set_inputs.get("when", "apply") == "apply"
            and after.get("sensitive_response_export_values") == ["primarySharedKey", "secondarySharedKey"]
            and not after.get("body") and not after.get("sensitive_body"))
    # resource_id is not an allowed input: it must be absent and still unknown (computed from the
    # primary's id at apply). The signed scope's revision pin and the baseline's file fingerprint fix the module code that binds it.
    require(after.get("resource_id") is None and unknown.get("resource_id") is True)


def assert_applied_helper(s, address, r, values):
    """A helper after apply, from state or a later plan's before. Every value is known by now."""
    kind, provider = helper_set(s)[address]
    require(r["type"] == kind and r["provider_name"] == provider and isinstance(values, dict))
    primary = s["targets"][s["drift_address"]]
    set_inputs = {k: v for k, v in values.items() if v not in (None, [], {})}
    if kind == "time_sleep":
        require(set(set_inputs) <= HELPER_INPUTS[kind] | {"id", "triggers"})
        require(all(set_inputs[k] == "30s" for k in HELPER_INPUTS[kind] & set(set_inputs)))
        triggers = {"workspace_id": primary["id"]} if ".lock_removal[" in address else None
        require((values.get("triggers") or None) == triggers)
        return
    require(set(set_inputs) <= HELPER_INPUTS[kind] | {"id", "exist", "output", "resource_id", "sensitive_output",
                                                      "response_export_values"})
    require(set_inputs.get("action") == "sharedKeys" and set_inputs.get("method") == "POST"
            and set_inputs.get("type") == primary["arm_type"] and set_inputs.get("when", "apply") == "apply"
            and values.get("resource_id") == primary["id"]
            and values.get("sensitive_response_export_values") == ["primarySharedKey", "secondarySharedKey"]
            and not values.get("response_export_values"))


def assert_plain_change(r, ch, address):
    suffix = r["type"] + "." + r["name"]
    module = r.get("module_address", "")
    require(re.fullmatch(re.escape((module + "." if module else "") + suffix) + r'(?:\[(?:\d+|"[^"]+")\])?', address))
    require(not any(k in r for k in ("deposed", "previous_address")) and not any(
        k in ch for k in ("importing", "generated_config")) and not ch.get("replace_paths"))


def acr_endpoint_inputs(values):
    # Azure allocates these fields. All user-controlled inputs still compare exactly,
    # and the allocated NIC's exact ARM ID is checked before proof and deletion.
    values = {k: v for k, v in values.items()
              if k not in {"custom_dns_configs", "network_interface", "private_dns_zone_configs"}}
    for field, output in (("private_service_connection", "private_ip_address"),
                          ("private_dns_zone_group", "id")):
        values[field] = [{k: v for k, v in item.items() if k != output} for item in values[field]]
    return values


def drop_assigned(original, resolved, unknown):
    """Drop from both sides each value the create plan marked unknown and left empty. known_inputs lets
    only the server's ID and values Azure assigns be unknown among the inputs it lists, and scoped_values
    compares the server's ID. Assigned outputs, such as the endpoint's network interface, are not
    compared. Any other difference still fails."""
    if isinstance(unknown, dict) and isinstance(original, dict) and isinstance(resolved, dict):
        original, resolved = dict(original), dict(resolved)
        for key, flag in unknown.items():
            if flag is True:
                require(original.pop(key, None) is None)
                resolved.pop(key, None)
            elif key in original and key in resolved:
                original[key], resolved[key] = drop_assigned(original[key], resolved[key], flag)
    elif isinstance(unknown, list) and isinstance(original, list) and isinstance(resolved, list):
        if len(unknown) == len(original) == len(resolved):
            pairs = [drop_assigned(*item) for item in zip(original, resolved, unknown)]
            original, resolved = [p[0] for p in pairs], [p[1] for p in pairs]
    return original, resolved


def lock_inputs(s, original, resolved):
    """A lock created in the same plan as its parent has no parent_id and no output yet. A later plan
    shows the primary's ID as parent_id and an empty output. Drop each from both sides only when the
    original lacked it and the later value is exactly that. Anything else still compares."""
    original, resolved = dict(original), dict(resolved)
    primary = s["targets"][s["drift_address"]]["id"]
    if original.get("parent_id") is None and resolved.get("parent_id") == primary:
        original.pop("parent_id", None)
        resolved.pop("parent_id")
    if original.get("output") in (None, {}) and resolved.get("output") in (None, {}):
        original.pop("output", None)
        resolved.pop("output", None)
    return original, resolved


def validate_plan(op, plan, s, owned, initial=None, held=frozenset()):
    """Require an exact set for deployment. Cleanup can use only surviving state."""
    require(op in FILES and op in s["operations"])
    require(plan["format_version"] == "1.2" and plan["complete"] is True and plan["errored"] is False
            and plan["applyable"] is True and plan.get("deferred_changes", []) == [] and plan.get("action_invocations", []) == [])
    require(isinstance(plan["configuration"]["root_module"], dict) and isinstance(plan["resource_changes"], list))
    variables = plan.get("variables", {})
    sub = variables.get("subscription_id", {}).get("value")
    require(isinstance(sub, str) and sha256(sub.encode()) == s["subscription_sha256"])
    if "resource_group_name" in variables:
        require(variables["resource_group_name"]["value"] == s["group"])
    if initial is not None:
        original_vars = dict(initial["variables"])
        if op == "unlock" or (op == "destroy" and variables.get("lock") == {"value": None}):
            require("lock" in original_vars and "unlock" in s["operations"])
            original_vars["lock"] = {"value": None}
        require(canonical(variables) == canonical(original_vars), "saved inputs changed")
    targets = s["targets"]
    require(targets and set(owned) <= targets.keys())
    require(all(targets[a]["id"] == i and i in s["temporary_ids"] for a, i in owned.items()))
    expected = set(owned) if op in CLEANUP else set(targets)
    # held: verified helpers in state. A retry with helpers is not supported and holds.
    require(not held or (op in CLEANUP | {"repair"} and held <= helper_set(s).keys()))
    require((expected or held) and (op != "create" or not owned))
    afters = managed(plan["planned_values"]["root_module"])
    prior = {} if initial is None else managed(initial["planned_values"]["root_module"])
    helpers, derived_by_address = create_allowances(op, plan, s)
    require((op == "create" and not prior) or (op != "create" and held <= prior.keys()
            and prior.keys() - helper_set(s).keys() == targets.keys()))
    seen, changed, remaining, removed = set(), set(), set(), set()
    for r in plan["resource_changes"]:
        ch, address = r["change"], r["address"]
        if r["mode"] == "data":
            require(ch["actions"] in (["read"], ["no-op"]))
            continue
        if address in helpers:
            require(r["mode"] == "managed" and address not in seen and address not in targets)
            assert_plain_change(r, ch, address)
            helper_values(s, address, r, ch, afters)
            seen.add(address)
            continue
        if address in held:
            require(r["mode"] == "managed" and address not in seen and address not in targets)
            assert_plain_change(r, ch, address)
            seen.add(address)
            assert_applied_helper(s, address, r, ch["before"])
            # Unlock sets lock to null, which removes only the pause that follows the lock.
            gone = op in ("destroy", "destroy-retry") or (op == "unlock" and ".lock_removal[" in address)
            require(ch["actions"] == ["delete" if gone else "no-op"])
            if gone:
                require(ch["after"] is None)
                removed.add(address)
            else:
                require(canonical(ch["before"]) == canonical(ch["after"])
                        and canonical(afters[address]["values"]) == canonical(ch["after"]))
                remaining.add(address)
            continue
        require(r["mode"] == "managed" and address in expected and address not in seen)
        seen.add(address)
        t = targets[address]
        provider = "azure/azapi" if t["type"].startswith("azapi_") else "hashicorp/azurerm"
        require(r["type"] == t["type"] and r["provider_name"] == "registry.terraform.io/" + provider)
        assert_plain_change(r, ch, address)
        before, after = ch["before"], ch["after"]
        action = "create" if address not in owned else "no-op"
        if op == "repair" and address == s["drift_address"]:
            action = "update"
        if op in ("destroy", "destroy-retry") or (op == "unlock" and lock(t)):
            action = "delete"
        require(ch["actions"] == [action])
        if action != "no-op":
            changed.add(address)
        if action == "create":
            require(before is None and op in ("create", "retry"))
        else:
            require(address in owned and before["id"] == t["id"] and azure_name(t, before) == t["name"])
            if t["type"].startswith("azapi_"):
                require(before["type"] == t["arm_type"])
        if action == "delete":
            require(after is None and t["id"] in s["temporary_ids"])
            if lock(t):
                approved_lock(s, t, before)
                require("unlock" in s["operations"] and s["drift_address"] in owned)
                if t["type"] == "azurerm_management_lock":
                    require(op == "unlock")
            continue
        remaining.add(address)
        resource = afters.get(address)
        require(resource and all(resource[k] == r[k] for k in ("name", "provider_name", "type")))
        require(isinstance(after, dict) and canonical(resource["values"]) == canonical(after))
        scoped_values(s, t, after, ch["after_unknown"], derived_by_address.get(address, frozenset()))
        if action == "no-op":
            require(canonical(before) == canonical(after))
        if action == "update":
            unknown = ch["after_unknown"]
            output = recomputed_output(t, unknown, after)
            require(plan_targets.known({k: v for k, v in unknown.items() if not (output and k == "output")}))
            assert_repair(s["service"], address, t, before, after, output)
        if prior:
            # Tolerate only an assigned ID where the original create had none.
            original = prior[address]["values"]
            resolved = dict(after)
            if original.get("id") is None and resolved.get("id") == t["id"]:
                resolved.pop("id")
                if "id" in original:
                    resolved["id"] = None
            if lock(t) and t["type"] == "azapi_resource":
                original, resolved = lock_inputs(s, original, resolved)
            if s["service"] == "container-registry" and t["type"] == PRIVATE_ENDPOINT:
                original, resolved = acr_endpoint_inputs(original), acr_endpoint_inputs(resolved)
            if s["service"] == "postgresql-flexible-server":
                first, = [r["change"]["after_unknown"] for r in initial["resource_changes"] if r["address"] == address]
                if t["type"] == LOCK_PRIMARY[s["service"]] and original.get("zone") is None:
                    # Azure picks the zone, but the provider does not mark it unknown. A zone we chose still compares.
                    first = dict(first, zone=True)
                original, resolved = drop_assigned(original, resolved, first)
            require(canonical(original) == canonical(resolved), "different desired configuration")
    require(seen == expected | helpers | held and remaining | helpers == afters.keys() and (changed or removed))
    if op == "repair":
        require(changed == {s["drift_address"]})
    if op == "unlock":
        require(changed == {a for a in owned if lock(targets[a])})
    if op in ("destroy", "destroy-retry"):
        require(s["service"] != "container-registry" and changed == expected)


def files(root, *, runtime=None):
    """Fingerprint contents, not mtimes. State is checked separately for each plan."""
    result = {}
    require(root.is_dir() and root.resolve() == root)
    for path in sorted(root.rglob("*")):
        require(not path.is_symlink())
        if path.is_dir() or "__pycache__" in path.parts:
            continue
        if path.parent == runtime and path.name in {"terraform.tfstate", "terraform.tfstate.backup", ".terraform.tfstate.lock.info"}:
            continue
        result[path.relative_to(root).as_posix()] = file_hash(path)
    require(result)
    return sha256(canonical(result))


def revision():
    sha = run("git", "-C", str(ROOT), "rev-parse", "HEAD").decode().strip()
    require(re.fullmatch("[a-f0-9]{40}", sha))
    require(not run("git", "-C", str(ROOT), "status", "--porcelain", "--untracked-files=all"), "dirty checkout")
    return sha


def current_ids(group):
    ids = parse(run("az", "resource", "list", "-g", group, "--query", "[].id", "-o", "json", "--only-show-errors"))
    require(isinstance(ids, list) and len(ids) == len(set(ids)))
    return set(ids)


def acr_current_ids(s, acr):
    """Include child resources that ARM's group inventory may omit."""
    group = s["group"]
    members = current_ids(group)
    for parent, command in (("vnet", ("vnet", "subnet", "list", "--vnet-name")),
                            ("zone", ("private-dns", "link", "vnet", "list", "-z"))):
        if acr[parent] in members:
            resource = parse(run("az", "resource", "show", "--ids", acr[parent],
                                 "-o", "json", "--only-show-errors"))
            require(resource["id"] == acr[parent]
                    and resource["tags"]["aac-plan-scope"] == os.environ["AAC_PLAN_SCOPE_SHA256"])
            children = parse(run("az", "network", *command, acr[parent].rsplit("/", 1)[1], "-g", group,
                                 "--query", "[].id", "-o", "json", "--only-show-errors"))
            require(isinstance(children, list) and all(isinstance(child, str) for child in children))
            members.update(children)
    require(members <= set(s["temporary_ids"]), "unowned registry kit resource")
    if acr["link"] in members:
        link = parse(run("az", "resource", "show", "--ids", acr["link"], "--api-version", "2018-09-01",
                         "-o", "json", "--only-show-errors"))
        require(link["properties"]["virtualNetwork"]["id"] == acr["vnet"]
                and link["properties"]["registrationEnabled"] is False, "unverified private DNS link")
    return members


def acr_empty_zone(s, acr):
    records = parse(run("az", "network", "private-dns", "record-set", "list", "-g", s["group"],
                        "-z", acr["zone"].rsplit("/", 1)[1], "-o", "json", "--only-show-errors"))
    require(isinstance(records, list) and all(r["name"] == "@" and
            r["type"].lower() == "microsoft.network/privatednszones/soa" for r in records),
            "unexpected private DNS records")


def acr_nic(acr, members, *, require_zone=False):
    if acr["endpoint"] not in members:
        require(acr["nic"] not in members, "orphan private endpoint NIC")
        return
    endpoint = parse(run("az", "resource", "show", "--ids", acr["endpoint"],
                         "--api-version", "2024-05-01", "-o", "json", "--only-show-errors"))
    require(endpoint["id"] == acr["endpoint"]
            and {i["id"] for i in endpoint["properties"]["networkInterfaces"]} == {acr["nic"]}
            and [connection["properties"]["privateLinkServiceId"] for connection in
                 endpoint["properties"].get("manualPrivateLinkServiceConnections", []) +
                 endpoint["properties"].get("privateLinkServiceConnections", [])] == [acr["registry"]]
            and acr["nic"] in members, "unverified private endpoint NIC")
    groups = parse(run("az", "rest", "--method", "get", "--url",
                       f"{acr['endpoint']}/privateDnsZoneGroups?api-version=2024-05-01", "-o", "json",
                       "--only-show-errors"))
    require(isinstance(groups["value"], list) and not groups.get("nextLink"), "unverified endpoint DNS zone group")
    if not groups["value"] and not require_zone:
        return
    group, = groups["value"]
    config, = group["properties"]["privateDnsZoneConfigs"]
    require(group["name"] == "default"
            and config["properties"]["privateDnsZoneId"] == acr["zone"], "unverified endpoint DNS zone group")

def runtime(work, tfdir, args):
    require(tfdir.is_relative_to(work / "terraform") and (tfdir / ".terraform.lock.hcl").is_file())
    require(not any(os.environ.get(k) for k in ("TF_DATA_DIR", "TF_CLI_ARGS", "TF_WORKSPACE", "TF_CLI_CONFIG_FILE")))
    backend = tfdir / ".terraform/terraform.tfstate"
    if backend.exists():
        require(parse(backend.read_bytes())["backend"]["type"] == "local")
    var_files = {a: file_hash(Path(a.partition("=")[2])) for a in args if a.startswith("-var-file=")}
    env = {k: v for k, v in os.environ.items() if k.startswith(("TF_", "ARM_"))}
    return sha256(canonical([files(work / "terraform", runtime=tfdir), str(tfdir), args, var_files, env]))


def baseline(s, checkov, keep):
    inventory(s["inventory_sha256"], s["accepted_gaps"], s["service"])
    plan_targets.policy_contract(s["service"], s["targets"])
    mandatory(s, keep)
    tools = {}
    for tool in ("terraform", "az", "opa", checkov, sys.executable):
        executable = shutil.which(tool)
        require(executable)
        tools[tool] = file_hash(Path(executable).resolve())
    return sha256(canonical([s, tools, keep, platform.system(), platform.machine(),
                             files(ROOT / "infra/policy-as-code"), files(ROOT / "infra/tests/azure")]))


def state_resources(tfdir):
    state = parse(run("terraform", "-chdir=" + str(tfdir), "show", "-json"))
    return managed(state["values"]["root_module"])


def state_ids(tfdir):
    return {a: r["values"]["id"] for a, r in state_resources(tfdir).items()}


def owned_state(tfdir, s):
    """Split state into resource IDs to match against targets, and verified helper addresses."""
    resources = state_resources(tfdir)
    held = resources.keys() & helper_set(s).keys() if s["service"] in HELPERS else set()
    for address in held:
        assert_applied_helper(s, address, resources[address], resources[address]["values"])
    return {a: r["values"]["id"] for a, r in resources.items() if a not in held}, held


def render(tfdir, plan):
    return parse(run("terraform", "-chdir=" + str(tfdir), "show", "-json", str(plan)))


def group_cleanup(s, original, own_id, tfdir, prepared):
    # A type match or kit tag alone is insufficient. A refused Terraform
    # cleanup must never be followed by CLI deletion. ACR uses prevent_destroy.
    require("group-cleanup" in s["operations"])
    allowed = set(s["prerequisites"]) if prepared else set()
    acr = acr_layout(s)
    if acr:
        members = acr_current_ids(s, acr)
        if own_id:
            require(own_id == acr["registry"] and original and prepared
                    and state_ids(tfdir) == {a: t["id"] for a, t in s["targets"].items()})
            acr_nic(acr, members)
            allowed.update((acr["registry"], acr["endpoint"], acr["nic"]))
        require(members <= allowed, "unowned or unproven registry cleanup resource")
        require(parse(run("az", "lock", "list", "-g", s["group"], "-o", "json", "--only-show-errors")) == [],
                "remaining locks")
        return
    if own_id:
        require(s["service"] == "container-registry" and "delete-registry" in s["operations"] and original)
        owned = state_ids(tfdir)
        require(len(owned) == 1)
        address, resource_id = next(iter(owned.items()))
        require(resource_id == own_id == s["targets"][address]["id"] and own_id in s["temporary_ids"])
        allowed.add(own_id)
    require(current_ids(s["group"]) <= allowed, "unowned resource")
    require(parse(run("az", "lock", "list", "-g", s["group"], "-o", "json", "--only-show-errors")) == [],
            "remaining locks")


def deletion_checks(op, plan, s, snapshot):
    policies = ["owned-temporary-ids", "authorised-" + op]
    if s["service"] == "event-hubs" and op != "unlock":
        # Only the independent, expiring run scope can grant these removals.
        # Never consume approved.json generated for the kit's negative test.
        removal = [{"address": r["address"], "approved_by": s["approved_by"], "change": s["change"]}
                   for r in plan["resource_changes"] if r["mode"] == "managed"
                   and r["type"] in ("azurerm_eventhub_namespace", "azurerm_eventhub")]
        if removal:
            approval = snapshot.parent / "approved-removals.json"
            approval.write_bytes(canonical({"eventhubs_approved_removals": removal}))
            source = plan_targets.OPA / "event-hubs" / "EH_STD_011.rego"
            require(source.is_file())
            def denials(*extra):
                result = parse(run("opa", "eval", "--format=json", "--input", str(snapshot), "--data", str(source.parent),
                                   *extra, "data.eventhubs.guardrails.deny"))
                item, = result["result"]
                expression, = item["expressions"]
                return expression["value"]

            denied = denials()
            require(isinstance(denied, list) and len(denied) == len(removal))
            for entry in removal:
                require(any(msg.startswith("EH-STD-011 " + entry["address"] + ":") for msg in denied))
            require(denials("--data", str(approval)) == [])
            policies.append("EH-STD-011")
    return policies


def decide(args, values, evidence):
    op, service, work, tfdir, group, checkov, expected, prepared, original, keep, filename = args
    sub, own_id, *variables = values
    work, tfdir = Path(work), Path(tfdir)
    require(work.resolve() == work and work.is_dir() and (work.stat().st_mode & 0o077) == 0)
    require(tfdir.resolve() == tfdir and tfdir.is_relative_to(work / "terraform") and keep in ("0", "1"))
    require(op in FILES.keys() | PRECHECKS | {"group-cleanup"} and service in DRIFT)
    evidence.update(operation=op, revision=revision())
    s = authority(work, service, group, sub, evidence["revision"])
    # Claimed by the scope file. baseline() compares them with the real inventory later.
    evidence.update(inventory_sha256=s["inventory_sha256"],
                    accepted_gaps_sha256=sha256(canonical(s["accepted_gaps"])))
    require(op in PRECHECKS or op in s["operations"])
    require(os.environ.get("ARM_SUBSCRIPTION_ID", sub) == sub)
    require(run("az", "account", "show", "--query", "id", "-o", "tsv", "--only-show-errors").decode().strip() == sub)
    if prepared or op == "prepare":
        require(os.environ.get("TF_VAR_subscription_id") == sub)
    base = baseline(s, checkov, keep == "1")
    evidence["checks"] = ["authority", "dependency-inventory", "tool-and-policy-bytes"]
    if op == "preflight":
        require(not (work / "terraform").exists())
        if acr_layout(s):
            registration = run("az", "provider", "show", "--namespace", "Microsoft.Network", "--query",
                               "registrationState", "-o", "tsv", "--only-show-errors")
            require(registration.decode().strip() == "Registered", "Microsoft.Network is not registered")
        return base
    require(base == expected, "changed scope or dependencies")
    if op in ("delete-member", "delete-empty-group"):
        acr = acr_layout(s)
        members = acr_current_ids(s, acr) if acr else current_ids(group)
        allowed = set(s["prerequisites"])
        if service == "container-registry" and "delete-registry" in s["operations"]:
            allowed.update(t["id"] for t in s["targets"].values())
        if op == "delete-member":
            if acr:
                require(prepared and original and runtime(work, tfdir, variables) == prepared
                        and file_hash(work / "plan.tfplan") == original
                        and state_ids(tfdir) == {a: t["id"] for a, t in s["targets"].items()})
                acr_nic(acr, members)
                # Delete parents after their dependants. The endpoint and vnet
                # own the NIC and subnet respectively; neither is a CLI target.
                order = [acr[k] for k in ("endpoint", "registry", "link", "zone", "vnet")]
                require(next((id_ for id_ in order if id_ in members), None) == own_id)
                if own_id == acr["zone"]:
                    acr_empty_zone(s, acr)
                if own_id == acr["vnet"]:
                    peerings = parse(run("az", "network", "vnet", "peering", "list", "-g", group, "--vnet-name",
                                         acr["vnet"].rsplit("/", 1)[1], "-o", "json", "--only-show-errors"))
                    require(peerings == [], "unexpected virtual network peerings")
            else:
                require(own_id in members and members <= allowed)
        else:
            require(not members and keep == "0" and "delete-group" in s["operations"])
        require(parse(run("az", "lock", "list", "-g", group, "-o", "json", "--only-show-errors")) == [])
        require(time.time() < s["expires"])
        evidence["checks"].append("owned-group-contents")
        return base
    if op == "prepare":
        acr = acr_layout(s)
        require((acr_current_ids(s, acr) if acr else current_ids(group)) == set(s["prerequisites"]))
        if acr:
            acr_empty_zone(s, acr)
        require(not (tfdir / "terraform.tfstate").exists())
        return runtime(work, tfdir, variables)
    if prepared:
        require(runtime(work, tfdir, variables) == prepared, "changed inputs")
    if op in ("before-proof", "before-drift"):
        require(prepared and file_hash(work / "plan.tfplan") == original)
        owned, held = owned_state(tfdir, s)
        require(owned == {a: t["id"] for a, t in s["targets"].items()})
        require(s["service"] not in HELPERS or held == helper_set(s).keys())
        acr = acr_layout(s)
        members = acr_current_ids(s, acr) if acr else current_ids(group)
        require(members <= set(s["temporary_ids"]))
        if acr:
            acr_nic(acr, members, require_zone=True)
            require({acr["registry"], acr["endpoint"]} <= members)
        if service in LOCKED:
            actual = parse(run("az", "lock", "list", "-g", group, "-o", "json", "--only-show-errors"))
            primary = primary_id(s)
            require(primary in members and len(actual) == 1 and actual[0]["level"] == "CanNotDelete")
            require(actual[0]["id"].lower().startswith(primary.lower() + "/providers/microsoft.authorization/locks/"))
            require({actual[0]["id"]} == {t["id"] for t in s["targets"].values() if lock(t)})
        evidence["checks"].append("owned-targets")
        require(time.time() < s["expires"])
        return base
    if op == "group-cleanup":
        if own_id:
            require(prepared and file_hash(work / "plan.tfplan") == original)
        group_cleanup(s, original, own_id, tfdir, prepared)
        evidence["checks"].append("owned-group-contents")
        require(time.time() < s["expires"])
        return base

    path = Path(filename)
    require(prepared and path.parent == work and path.name in {name + ".tfplan" for name in FILES[op]})
    require(path.stat().st_size > 0)
    digest = file_hash(path)
    initial = None
    owned, held = {}, set()
    if op == "create":
        require(not original and not (tfdir / "terraform.tfstate").exists())
    else:
        first = work / "plan.tfplan"
        require(file_hash(first) == original)
        initial = render(tfdir, first)
        owned, held = owned_state(tfdir, s)
    plan = render(tfdir, path)
    if op == "create":
        require(canonical(parse((work / "plan.json").read_bytes())) == canonical(plan))
    validate_plan(op, plan, s, owned, initial, held)
    with tempfile.TemporaryDirectory(dir=work) as tmp:
        snapshot = Path(tmp) / "plan.json"
        data = canonical(plan)
        snapshot.write_bytes(data)
        if op in CLEANUP:
            checked = deletion_checks(op, plan, s, snapshot)
        else:
            helpers, derived_by_address = create_allowances(op, plan, s)
            checked = plan_targets.evaluate(service, plan, snapshot, s["targets"], checkov,
                                            helpers=helpers | held, derived_by_address=derived_by_address)
        require(checked and file_hash(snapshot) == sha256(data))
    evidence["checks"].extend(checked)
    # Retain no reusable allow token. Re-read the protected inputs after the
    # evaluators and compare the actual binary, not a count or a JSON filename.
    require(revision() == evidence["revision"] and baseline(s, checkov, keep == "1") == base)
    require(runtime(work, tfdir, variables) == prepared)
    if initial is not None:
        require(file_hash(first) == original and owned_state(tfdir, s) == (owned, held))
    else:
        require(not (tfdir / "terraform.tfstate").exists())
        require(canonical(parse((work / "plan.json").read_bytes())) == data)
    require(authority(work, service, group, sub, evidence["revision"]) == s)
    require(run("az", "account", "show", "--query", "id", "-o", "tsv", "--only-show-errors").decode().strip() == sub)
    require(file_hash(path) == digest and time.time() < s["expires"])
    evidence["binding"] = sha256(canonical([digest, base, prepared, op, path.name, checked]))
    return digest


def main():
    evidence = {"operation": "unknown", "outcome": "hold", "checks": [], "gap": "missing or changed evidence"}
    digest = None
    try:
        data = sys.stdin.buffer.read().decode().split("\0")
        require(data.pop() == "")
        digest = decide(sys.argv[1:], data, evidence)
        evidence.update(outcome="allow", gap=None)
    except Exception:  # Any failure holds and leaves a record. SystemExit and Ctrl-C still stop the process.
        print("Decision refused. Verify scope, expiry, dependencies, plan, policy coverage and ownership.", file=sys.stderr)
    if len(sys.argv) > 3:
        try:
            path = Path(sys.argv[3]) / "decisions.jsonl"
            flags = os.O_APPEND | os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW
            with os.fdopen(os.open(path, flags, 0o600), "ab") as stream:
                require(os.fstat(stream.fileno()).st_nlink == 1)
                stream.write(canonical(evidence))
        except (ValueError, OSError):
            print("Cannot record a private decision. Stopping.", file=sys.stderr)
            return 1
    if digest is None:
        return 1
    print(digest)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
