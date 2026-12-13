#!/usr/bin/env python3
"""Validate an ACR inventory and run both policy engines on one plan snapshot."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
ACR = "azurerm_container_registry"
PROVIDER = "registry.terraform.io/hashicorp/azurerm"
AZAPI_TYPES = ("azapi_resource", "azapi_update_resource")
AZAPI_ACR = "microsoft.containerregistry/registries"
CHECKS = {
    "CKV_AAC_ACR_001": "GR-001",
    "CKV_AAC_ACR_002": "GR-002",  # Historical admin check runs alongside ACR-STD-004.
    "CKV_AAC_ACR_003": "GR-003",
    "CKV_AAC_ACR_STD_004": "ACR-STD-004",
    "CKV_AAC_ACR_STD_005": "ACR-STD-005",
}
IDENT = r"[A-Za-z_][A-Za-z0-9_-]*"
INDEX = r'\[(?:0|[1-9][0-9]*|"(?:[^"\\\x00-\x1f]|\\(?:["\\/bfnrt]|u[0-9a-fA-F]{4}))*")\]'
MODULE = rf"module\.{IDENT}(?:{INDEX})?"
ADDRESS = re.compile(rf"(?:{MODULE}\.)*{ACR}\.{IDENT}(?:{INDEX})?\Z")
MODULE_ADDRESS = re.compile(rf"{MODULE}(?:\.{MODULE})*\Z")
FLAGS = ("public_network_access_enabled", "admin_enabled", "anonymous_pull_enabled")
FIELDS = (*FLAGS, "tags")


class ScanError(Exception):
    pass


def require(condition, message):
    if not condition:
        raise ScanError(message)


def no_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key: {key}")
        result[key] = value
    return result


def parse_plan(data):
    try:
        return json.loads(
            data,
            object_pairs_hook=no_duplicate_keys,
            parse_constant=lambda value: (_ for _ in ()).throw(ScanError(f"invalid JSON constant: {value}")),
        )
    except (ValueError, UnicodeError, RecursionError) as error:
        raise ScanError(f"invalid plan JSON: {error}") from error


def exclude_azapi_registry(address, values):
    # Neither engine checks an AzAPI registry. Identify unrelated types explicitly.
    kind = values.get("type") if isinstance(values, dict) else None
    name = kind.partition("@")[0].strip().lower() if isinstance(kind, str) else ""
    require(re.fullmatch(r"[a-z0-9.-]+(?:/[a-z0-9._-]+)+", name) and name != AZAPI_ACR,
            f"azapi registry or unknown azapi type cannot be checked: {address}")


def validate_plan(plan, expected):
    require(expected and len(expected) == len(set(expected)), "supply a non-empty, unique expected ACR inventory")
    require(all(isinstance(a, str) and ADDRESS.fullmatch(a) for a in expected), "invalid expected ACR address")
    require(isinstance(plan, dict), "plan must be a JSON object")
    require(plan.get("format_version") == "1.2", "only Terraform show JSON format 1.2 is supported")
    require(isinstance(plan.get("terraform_version"), str) and re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:[-+][0-9A-Za-z.+-]+)?", plan["terraform_version"]), "missing or invalid Terraform version")
    require(plan.get("complete") is True and plan.get("errored") is False, "plan must be complete and not errored")
    require(plan.get("deferred_changes", []) == [], "deferred changes are not supported")
    require(isinstance(plan.get("configuration"), dict) and isinstance(plan["configuration"].get("root_module"), dict), "missing plan configuration")
    planned = plan.get("planned_values")
    require(isinstance(planned, dict) and isinstance(planned.get("root_module"), dict), "missing planned root module")
    changes = plan.get("resource_changes")
    require(isinstance(changes, list), "missing resource changes")
    registries = {}
    names = {}
    seen = set()

    def visit(module, module_address=""):
        require(isinstance(module, dict), "invalid planned module")
        resources = module.get("resources", [])
        children = module.get("child_modules", [])
        require(isinstance(resources, list) and isinstance(children, list), "invalid planned module contents")
        for resource in resources:
            require(isinstance(resource, dict), "invalid planned resource")
            require(resource.get("mode") in ("managed", "data") and all(
                isinstance(resource.get(key), str) and resource[key]
                for key in ("address", "type", "name", "provider_name")
            ), "invalid planned resource identity")
            require(resource["address"] not in seen, "duplicate planned resource address")
            seen.add(resource["address"])
            if resource["mode"] == "managed" and resource["type"] in AZAPI_TYPES:
                exclude_azapi_registry(resource["address"], resource.get("values"))
            if resource.get("type") != ACR:
                continue
            if resource["mode"] == "data":
                continue
            address = resource.get("address")
            name = resource.get("name")
            require(isinstance(address, str) and ADDRESS.fullmatch(address), "invalid planned ACR address")
            require(isinstance(name, str) and re.fullmatch(IDENT, name), "invalid planned ACR name")
            prefix = f"{module_address}." if module_address else ""
            require(re.fullmatch(re.escape(prefix + ACR + "." + name) + rf"(?:{INDEX})?", address), f"ACR address does not match module/name: {address}")
            require(resource.get("provider_name") == PROVIDER, f"unexpected ACR provider: {address}")
            require(address not in registries, f"duplicate planned ACR address: {address}")
            require(isinstance(resource.get("values"), dict), f"missing ACR values: {address}")
            registries[address] = resource["values"]
            names[address] = name
        for child in children:
            require(isinstance(child, dict), "invalid child module")
            address = child.get("address")
            require(isinstance(address, str) and MODULE_ADDRESS.fullmatch(address), "invalid child module address")
            prefix = f"{module_address}." if module_address else ""
            require(re.fullmatch(re.escape(prefix) + MODULE, address), f"child module is not under its parent: {address}")
            visit(child, address)

    visit(planned["root_module"])
    require(set(registries) == set(expected), "planned managed ACR addresses do not match expected inventory")
    found = set()
    for resource in changes:
        require(isinstance(resource, dict), "invalid resource change")
        require(resource.get("mode") in ("managed", "data") and all(
            isinstance(resource.get(key), str) and resource[key]
            for key in ("address", "type", "name", "provider_name")
        ) and isinstance(resource.get("change"), dict), "invalid resource change identity")
        if resource["mode"] == "managed" and resource["type"] in AZAPI_TYPES:
            change = resource["change"]
            unknown = change.get("after_unknown", {})
            require(isinstance(unknown, dict) and unknown.get("type", False) is False, "unknown azapi type")
            if change.get("before") is not None:
                exclude_azapi_registry(resource["address"], change["before"])
            if change.get("actions") != ["delete"] or change.get("after") is not None or change.get("before") is None:
                exclude_azapi_registry(resource["address"], change.get("after"))
        if resource.get("type") != ACR:
            continue
        if resource["mode"] == "data":
            continue
        address = resource.get("address")
        require(isinstance(address, str) and address in registries and address not in found, "unexpected or duplicate ACR change address")
        require(resource.get("provider_name") == PROVIDER and resource.get("name") == names[address] and resource.get("deposed") is None, f"invalid ACR change identity: {address}")
        change = resource.get("change")
        require(isinstance(change, dict), f"missing ACR change: {address}")
        require(change.get("actions") in (["no-op"], ["create"], ["update"], ["delete", "create"], ["create", "delete"]), f"unsupported ACR actions: {address}")
        after = change.get("after")
        unknown = change.get("after_unknown")
        require(isinstance(after, dict) and isinstance(unknown, dict), f"missing ACR after/unknown values: {address}")
        for field in FIELDS:
            value = registries[address].get(field)
            require(field in registries[address] and field in after and value == after[field] and type(value) is type(after[field]), f"inconsistent ACR {field}: {address}")
            flag = unknown.get(field, False)
            require(flag is False or (field == "tags" and isinstance(flag, dict) and all(v is False for v in flag.values())), f"unknown ACR {field}: {address}")
        require(all(type(after[key]) is bool for key in FLAGS) and isinstance(after["tags"], dict), f"invalid ACR policy values: {address}")
        found.add(address)
    require(found == set(expected), "ACR resource changes do not match expected inventory")


def show_plan(terraform, plan):
    try:
        result = subprocess.run(
            [terraform, "show", "-json", str(plan)], capture_output=True, check=False
        )
    except OSError as error:
        raise ScanError(f"could not start Terraform: {error}") from error
    require(result.returncode == 0, f"terraform show failed with exit {result.returncode}")
    return result.stdout


def run_tool(command):
    try:
        result = subprocess.run(command, capture_output=True, text=True, check=False)
    except OSError as error:
        raise ScanError(f"could not start {command[0]}: {error}") from error
    require(result.returncode == 0, f"{Path(command[0]).name} failed with exit {result.returncode}")
    try:
        return json.loads(result.stdout, object_pairs_hook=no_duplicate_keys)
    except (ValueError, RecursionError) as error:
        raise ScanError(f"{Path(command[0]).name} returned invalid JSON") from error


def require_passes(engine, rows, expected, checks, address_key, id_key):
    require(isinstance(rows, list), f"invalid {engine} evaluations")
    required = {(address, check) for address in expected for check in checks}
    require(required and len(rows) == len(required), f"incomplete {engine} evaluations")
    for row in rows:
        require(isinstance(row, dict), f"invalid {engine} evaluation")
        address, check = row.get(address_key), row.get(id_key)
        require(isinstance(address, str) and isinstance(check, str) and (address, check) in required,
                f"unexpected or repeated {engine} evaluation")
        required.remove((address, check))
        if engine == "Checkov":
            result = row.get("check_result")
            require(isinstance(result, dict) and result.get("result") == "PASSED", "invalid Checkov pass")
        else:
            require(row.get("passed") is True, "invalid OPA pass")


def checkov_command(snapshot, checkov):
    return [
        checkov, "-f", str(snapshot), "--framework", "terraform_plan",
        "--external-checks-dir", str(ROOT / "checkov" / "acr"),
        "--check", ",".join(sorted(CHECKS)), "--skip-download", "-o", "json",
    ]


def opa_command(snapshot, opa):
    return [
        opa, "eval", "--format=json", "--input", str(snapshot),
        "--data", str(ROOT / "opa" / "acr"), "data.acr.guardrails.decision",
    ]


def validate_checkov_report(report, expected):
    require(isinstance(report, dict) and isinstance(report.get("results"), dict), "invalid Checkov report")
    require(report.get("check_type") == "terraform_plan", "expected a Terraform plan report")
    results = report["results"]
    require(results.get("parsing_errors") == [], "Checkov parsing errors or missing diagnostics")
    require(results.get("failed_checks") == [] and results.get("skipped_checks") == [],
            "Checkov reported failed or skipped checks")
    summary = report.get("summary")
    counts = {"parsing_errors": 0, "failed": 0, "skipped": 0, "passed": len(expected) * len(CHECKS)}
    require(isinstance(summary, dict) and all(type(summary.get(k)) is int and summary[k] == v
                                              for k, v in counts.items()), "inconsistent Checkov summary")
    require_passes("Checkov", results.get("passed_checks"), expected, CHECKS, "resource", "check_id")


def opa_decision(report):
    require(isinstance(report, dict) and report.get("errors", []) == [], "invalid OPA report or evaluation error")
    results = report.get("result")
    require(isinstance(results, list) and len(results) == 1 and isinstance(results[0], dict),
            "expected one OPA result")
    expressions = results[0].get("expressions")
    require(isinstance(expressions, list) and len(expressions) == 1 and isinstance(expressions[0], dict),
            "expected one OPA expression")
    value = expressions[0].get("value")
    require(isinstance(value, dict) and isinstance(value.get("deny"), list), "invalid OPA decision")
    return value


def scan(snapshot, expected, checkov, opa):
    validate_checkov_report(run_tool(checkov_command(snapshot, checkov)), expected)
    decision = opa_decision(run_tool(opa_command(snapshot, opa)))
    require(not decision["deny"], "OPA reported denials")
    require_passes("OPA", decision.get("evaluations"), expected, CHECKS.values(), "address", "id")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path, help="protected saved Terraform plan file")
    parser.add_argument("--expected", action="append", required=True, help="exact managed ACR instance address; repeat for each")
    parser.add_argument("--terraform", default="terraform")
    parser.add_argument("--checkov", default="checkov")
    parser.add_argument("--opa", default="opa")
    args = parser.parse_args()
    try:
        data = show_plan(args.terraform, args.plan)
        plan = parse_plan(data)
        validate_plan(plan, args.expected)
        with tempfile.TemporaryDirectory(prefix="acr-plan-scan-") as directory:
            snapshot = Path(directory) / "plan.json"
            snapshot.write_bytes(data)
            scan(snapshot, args.expected, args.checkov, args.opa)
    except (ScanError, OSError) as error:
        print(f"ACR plan scan failed: {error}", file=sys.stderr)
        return 1
    print(f"ACR plan scan passed for {len(args.expected)} expected registries.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
