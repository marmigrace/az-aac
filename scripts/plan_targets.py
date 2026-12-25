"""Positive policy coverage for each target of a checked deployment plan.

The caller validates identities, actions, planned values and scope against a
separate run inventory. Keep the snapshot whole for cross-resource OPA rules.
"""

import ast
from collections import defaultdict
import json
from pathlib import Path
import subprocess

from dependency_inventory import canonical, unique


ROOT = Path(__file__).resolve().parents[1] / "infra/policy-as-code"
OPA = ROOT / "opa"
NETWORK = "microsoft.network/virtualnetworks"
CLUSTER = "microsoft.containerservice/managedclusters"
WORKSPACE = "microsoft.operationalinsights/workspaces"
LOCK = "microsoft.authorization/locks"
IDENTITY = "azurerm_user_assigned_identity"
CREDENTIAL = "azurerm_federated_identity_credential"
DELETE_LOCK = "azurerm_management_lock"
GR13 = "GR-001 GR-003"
GR123 = "GR-001 GR-002 GR-003"
VNET = {NETWORK: ("vnets", [3]), NETWORK + "/subnets": ("subnets", [1])}

# Directory, Checkov family, required OPA policies and required target kinds.
# Each kind maps to OPA collections and Checkov suffixes. A blank entry means
# only inventory checks apply to that supporting resource, never a policy pass.
PROFILES = {
    "container-registry": ("acr", "ACR", GR123, {
        "azurerm_container_registry": ("registries", [1, 2, 3]),
    }),
    "managed-identity": ("managed-identity", "MI", "GR-003", {
        IDENTITY: ("identities", [3]), CREDENTIAL: ("", []), DELETE_LOCK: ("", []),
    }),
    "event-hubs": ("event-hubs", "EH", GR123 + " EH-STD-009 EH-STD-011", {
        "azurerm_eventhub_namespace": ("namespaces taggable", [1, 2, 3]),
        "azurerm_private_endpoint": ("taggable", [3]),
        "azurerm_management_lock": ("locks", []),
        "azurerm_eventhub": ("", []),
    }),
    "postgresql-flexible-server": ("postgresql", "PG", GR123, {
        "azurerm_postgresql_flexible_server": ("servers taggable", [1, 3]),
        "azurerm_postgresql_flexible_server_configuration": ("configurations", [2]),
        "azurerm_private_endpoint": ("taggable", [3]),
        DELETE_LOCK: ("", []),
    }),
    "key-vault": ("key-vault", "KV", GR13 + " KV-STD-003 KV-STD-004 KV-STD-005", {
        "microsoft.keyvault/vaults": ("vaults taggable", [1, 3]),
        "microsoft.network/privateendpoints": ("taggable", [3]),
    }),
    "log-analytics-workspace": ("log-analytics", "LAW", GR13 + " LAW-STD-016", {
        WORKSPACE: ("workspaces", [1, 3]),
        LOCK: ("", []),
    }),
    "kubernetes-service": ("aks", "AKS", GR13 + " AKS-STD-002 AKS-STD-003 AKS-STD-004 AKS-STD-005", {
        CLUSTER: ("clusters", [1, 3]),
        CLUSTER + "/agentpools": ("pools", [1, 3]),
    }),
    "virtual-network": ("vnet", "VNET", GR13, VNET),
    "hub-spoke-platform": ("vnet", "VNET", GR13 + " HUB-STD-002 HUB-STD-007 HUB-STD-008", {
        **VNET, "azurerm_virtual_network_peering": ("peerings", []),
    }),
}
SUPPORT = {
    "container-registry": {"azurerm_private_endpoint"},
    "postgresql-flexible-server": {"azurerm_postgresql_flexible_server_active_directory_administrator",
                                   "azurerm_monitor_diagnostic_setting"},
    "virtual-network": {"azurerm_network_security_group"},
    "key-vault": {LOCK, "microsoft.network/privateendpoints/privatednszonegroups",
                  "azurerm_monitor_diagnostic_setting"},
    "kubernetes-service": {"azurerm_monitor_diagnostic_setting"},
}


# Resource types of the fixed helpers (plan_guard.HELPERS). Anything else is never skipped.
HELPER_TYPES = {"time_sleep", "azapi_resource_action"}


def _require(ok):
    if not ok:
        raise ValueError("incomplete or denied target policy evaluation")


def _kind(target):
    kind = target["type"]
    if kind in ("azapi_resource", "azapi_update_resource"):
        arm, _, version = target["arm_type"].lower().partition("@")
        _require(version and "@" not in version and (kind == "azapi_resource" or arm == CLUSTER + "/agentpools"))
        return arm
    _require(kind.startswith("azurerm_"))
    return kind


def _syntax(path):
    try:
        return ast.parse(path.read_bytes())
    except (OSError, SyntaxError):
        raise ValueError("unreadable policy contract") from None


def _acr_checks():
    """Read the scanner's declared contract without importing or executing it."""
    base = {f"CKV_AAC_ACR_00{i}": f"GR-00{i}" for i in range(1, 4)}
    extended = base | {f"CKV_AAC_ACR_STD_00{i}": f"ACR-STD-00{i}" for i in (4, 5)}
    source = _syntax(ROOT / "acr/scan_plan.py")
    assignment, = [node.value for node in source.body if isinstance(node, ast.Assign)
                   and any(isinstance(t, ast.Name) and t.id == "CHECKS" for t in node.targets)]
    if isinstance(assignment, ast.Set):
        _require(len(assignment.elts) == len(base) and ast.literal_eval(assignment) == set(base))
        expected = base
    else:
        _require(isinstance(assignment, ast.Dict) and len(assignment.keys) == len(extended)
                 and ast.literal_eval(assignment) == extended)
        expected = extended
    rules = {f.stem.replace("_", "-") for f in (OPA / "acr").glob("*.rego") if not f.stem.endswith("_test")}
    _require(rules == set(expected.values()))
    actual = []
    for path in (ROOT / "checkov/acr").glob("*.py"):
        if path.stem != "__init__":
            check, = [ast.literal_eval(k.value) for k in ast.walk(_syntax(path))
                      if isinstance(k, ast.keyword) and k.arg == "id"]
            actual.append(check)
    _require(sorted(actual) == sorted(expected))
    return expected


def policy_contract(service, targets):
    """Derive required engine results from the reviewed inventory, never the plan."""
    _require(service in PROFILES)
    directory, family, policies, kinds = PROFILES[service]
    selected = defaultdict(set)
    checks = set()
    seen = set()
    for address, target in targets.items():
        kind = _kind(target)
        if kind in SUPPORT.get(service, ()):
            continue
        _require(kind in kinds)
        seen.add(kind)
        collections, suffixes = kinds[kind]
        for name in collections.split():
            selected[name].add(address)
        checks.update((address, f"CKV_AAC_{family}_{i:03d}") for i in suffixes)
    _require(seen == kinds.keys() and selected and checks)
    if service == "container-registry":
        mapping = _acr_checks()
        return directory, list(mapping.values()), dict(selected), {(a, c) for a in selected["registries"] for c in mapping}
    if service == "managed-identity":
        _require(len(targets) == 4 and len(selected["identities"]) == 1)
        prefix = next(iter(selected["identities"])).rsplit(IDENTITY + ".", 1)[0]
        slots = {prefix + CREDENTIAL + f".slot_{i:02d}[0]" for i in (1, 2)}
        _require({a for a, t in targets.items() if t["type"] == CREDENTIAL} == slots)
    return directory, policies.split(), dict(selected), checks


# Unknown flags can cover a whole object, a list or a nested member. Computed
# output fields such as the new resource ID are outside the policy inputs.
FIELDS = {
    "type", "name", "tags", "admin_enabled", "public_network_access_enabled", "anonymous_pull_enabled",
    "minimum_tls_version", "local_authentication_enabled", "network_rulesets", "private_service_connection",
    "lock_level", "scope", "value", "server_id", "allow_virtual_network_access", "allow_forwarded_traffic",
    "allow_gateway_transit", "use_remote_gateways", "body", "parent_id", "issuer", "subject", "audience",
    "resource_group_name", "resource_group_id", "resource_id", "target_resource_id", "parent", "location",
    "virtual_network_name", "virtual_network_id", "remote_virtual_network_id", "subnet_id", "network_security_group_id",
    "namespace_id", "namespace_name", "eventhub_name", "log_analytics_workspace_id", "private_dns_zone_group",
    "private_connection_resource_id", "private_dns_zone_ids", "user_assigned_identity_id", "identity", "identity_ids",
    "custom_network_interface_name", "subresource_names", "is_manual_connection", "request_message",
    "authentication", "delegated_subnet_id", "create_mode", "customer_managed_key",
    "storage_account_id", "eventhub_authorization_rule_id", "partner_solution_id",
}


def known(flag):
    """Only false leaves in a Terraform unknown-value bitmap are known."""
    if isinstance(flag, dict):
        return all(known(v) for v in flag.values())
    if isinstance(flag, list):
        return all(known(v) for v in flag)
    return flag is False


CONNECTION_ID = "private_connection_resource_id"


def endpoint_outputs(service, kind):
    """Kits whose private endpoint may hold the two values Azure assigns inside its blocks."""
    return kind == "azurerm_private_endpoint" and service in ("container-registry", "postgresql-flexible-server")


def known_inputs(unknown, *, assigned_outputs=False, derived=frozenset()):
    """derived: input names the caller proved are computed from pinned, known values.
    assigned_outputs: drop the two values Azure assigns inside a private endpoint's blocks."""
    if not isinstance(unknown, dict):
        return False
    flags = {key: unknown[key] for key in (unknown.keys() & FIELDS) - derived}
    dropped = {"private_service_connection": {CONNECTION_ID} & derived, "private_dns_zone_group": set()}
    if assigned_outputs:
        dropped["private_service_connection"] = dropped["private_service_connection"] | {"private_ip_address"}
        dropped["private_dns_zone_group"] = {"id"}
    for block, names in dropped.items():
        entries = flags.get(block)
        if names and isinstance(entries, list) and all(isinstance(entry, dict) for entry in entries):
            flags[block] = [{key: item for key, item in entry.items() if key not in names} for entry in entries]
    return known(flags)


def _report(command):
    result = subprocess.run(command, capture_output=True, check=False, timeout=90)
    _require(result.returncode == 0)
    parsed = json.loads(result.stdout, object_pairs_hook=unique)
    canonical(parsed)  # Reject non-finite numbers anywhere in the report.
    return parsed


def _opa(directory, policies, selected, snapshot):
    package = directory.replace("-", "") + ".guardrails"
    extended = directory == "acr" and "ACR-STD-004" in policies
    declaration = "\nresults contains" if extended else "\ndeny contains"
    for identifier in policies:
        source = OPA / directory / (identifier.replace("-", "_") + ".rego")
        _require(source.is_file())
        rule = source.read_text(encoding="utf-8")
        _require(f"package {package}" in rule.splitlines() and declaration in rule and identifier in rule)

    # Require a defined denial set for this kit as well as the repository-wide
    # check. Missing or empty selectors cannot count as successful evaluation.
    fields = ",".join(f'"{key}":[r.address | r := data.{package}.{key}[_]]' for key in selected)
    evaluations = '"evaluations":data.acr.guardrails.decision.evaluations,' if extended else ""
    query = ('{"deny": data.' + package + '.deny | {d | d := data[_].guardrails.deny[_]}, ' + evaluations +
             '"targets": {' + fields + '}}')
    report = _report(["opa", "eval", "--format=json", "--input", str(snapshot), "--data", str(OPA), query])
    _require(report.get("errors", []) == [])
    result, = report["result"]
    expression, = result["expressions"]
    decision = expression["value"]
    _require(decision["deny"] == [] and decision["targets"].keys() == selected.keys())
    if extended:
        rows = decision["evaluations"]
        _require(isinstance(rows, list) and all(row["passed"] is True for row in rows))
        required = [(address, rule) for address in selected["registries"] for rule in policies]
        _require(sorted((r["address"], r["id"]) for r in rows) == sorted(required))
    for key, addresses in selected.items():
        actual = decision["targets"][key]
        _require(isinstance(actual, list) and sorted(actual) == sorted(addresses))


def _checkov(directory, checks, snapshot, executable):
    path = ROOT / "checkov" / directory
    if directory != "acr":
        path /= "checks"
    ids = sorted({check for _, check in checks})
    report = _report([executable, "-f", str(snapshot), "--framework", "terraform_plan",
                      "--external-checks-dir", str(path), "--check", ",".join(ids), "--skip-download", "-o", "json"])
    results = report["results"]
    _require(report["check_type"] == "terraform_plan" and results["parsing_errors"] == [])
    summary = report["summary"]
    _require(type(summary["parsing_errors"]) is int and summary["parsing_errors"] == 0)
    for status in ("passed", "failed", "skipped"):
        rows = results[f"{status}_checks"]
        _require(isinstance(rows, list) and type(summary[status]) is int and summary[status] == len(rows))
    _require(results["failed_checks"] == results["skipped_checks"] == [])
    passed = results["passed_checks"]
    _require(all(row["check_result"]["result"] == "PASSED" for row in passed))
    actual = [(item["resource"], item["check_id"]) for item in passed]
    _require(sorted(actual) == sorted(checks))
    return ids


def _identity_inputs(changes, targets, identity):
    # MI's only Checkov rule checks tags. Independently match both federated
    # credentials against the kit's fixed inputs and verify the lock scope.
    expected = targets[identity]["id"]
    fixed = ROOT.parent / "tests/azure/managed-identity/managed-identity.tfvars.json"
    credentials = json.loads(fixed.read_bytes(), object_pairs_hook=unique)["federated_credentials"]
    _require(len(credentials) == 2)
    for address, after in changes.items():
        kind = targets[address]["type"]
        if kind == DELETE_LOCK:
            _require(after["scope"] == expected and after["lock_level"] == "CanNotDelete")
        if kind == CREDENTIAL:
            credential = credentials[0 if address.endswith("slot_01[0]") else 1]
            _require(after["parent_id"] == expected and after["audience"] == ["api://AzureADTokenExchange"])
            _require(all(after[k] == credential[k] for k in ("name", "issuer", "subject")))


def evaluate(service, plan, snapshot, targets, checkov, *, helpers=frozenset(), derived_by_address=None):
    """Return verified policy IDs. Never copy raw tool diagnostics to evidence."""
    try:
        snapshot_bytes = snapshot.read_bytes()
        contents = json.loads(snapshot_bytes, object_pairs_hook=unique)
        # Comparing canonical JSON distinguishes a false boolean from zero.
        _require(canonical(contents) == canonical(plan))
        directory, policies, selected, checks = policy_contract(service, targets)
        seen, helped = {}, set()
        derived_by_address = derived_by_address or {}
        for resource in plan["resource_changes"]:
            if resource["mode"] == "data":
                continue
            address = resource["address"]
            _require(resource["mode"] == "managed" and address not in seen)
            if address in helpers:
                # Fixed, non-target helpers were verified by the caller. Targets still must match exactly.
                _require(address not in targets and address not in helped and resource["type"] in HELPER_TYPES)
                helped.add(address)
                continue
            target = targets[address]
            _require(resource["type"] == target["type"])
            change = resource["change"]
            seen[address] = change["after"]
            unknown = change["after_unknown"]
            _require(known_inputs(unknown, assigned_outputs=endpoint_outputs(service, target["type"]),
                                  derived=derived_by_address.get(address, frozenset())))
            if service == "container-registry" and target["type"] == "azurerm_container_registry":
                _require(change["after"]["anonymous_pull_enabled"] is False)
            if resource["type"].startswith("azapi_"):
                _require(change["after"]["type"] == target["arm_type"])
        _require(seen.keys() == targets.keys() and helped == set(helpers))
        if service == "managed-identity":
            _identity_inputs(seen, targets, next(iter(selected["identities"])))
        _opa(directory, policies, selected, snapshot)
        _require(snapshot.read_bytes() == snapshot_bytes)
        checked = _checkov(directory, checks, snapshot, checkov)
        _require(snapshot.read_bytes() == snapshot_bytes)
        return sorted(policies + checked)
    except (KeyError, OSError, SyntaxError, ValueError, TypeError, AttributeError, RecursionError, subprocess.TimeoutExpired):
        raise ValueError("target policy evaluation failed") from None
