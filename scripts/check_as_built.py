"""Read back what Azure built and compare it with the resource standard.

Read-only. It runs `terraform output -json` in the deployed root, then
`az rest --method get` for each read in the service's as-built mapping
(infra/tests/azure/<service>/as-built.yaml). It writes evidence with a
pass or fail per requirement and never an Azure ID.

    python scripts/check_as_built.py event-hubs --terraform-dir <dir> [--evidence <file>]

Use the Azure CLI profile you deploy with (AZURE_CONFIG_DIR).
"""

import argparse
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_pattern_standards import requirements  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
UNSAFE = re.compile(
    r"/subscriptions/|[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}", re.I
)
MISSING = object()
# Private endpoint, network interface and private DNS record set reads.
NETWORK_API = "2024-05-01"
DNS_API = "2024-06-01"


def value(doc, path):
    for key in path.split(".") if path else []:
        if not isinstance(doc, dict) or key not in doc:
            return MISSING
        doc = doc[key]
    return doc


def explain(check, doc):
    """None when the check holds, otherwise why not."""
    found = value(doc, check.get("path", ""))
    shown = "missing" if found is MISSING else json.dumps(found)
    if "equals" in check:
        if found != check["equals"]:
            return f"{check['path']} is {shown.strip(chr(34))}, expected {json.dumps(check['equals']).strip(chr(34))}"
    elif "in" in check:
        if found not in check["in"]:
            return f"{check['path']} is {shown}, expected one of {check['in']}"
    elif "keys_not_empty" in check:
        tags = found if isinstance(found, dict) else {}
        absent = [k for k in check["keys_not_empty"] if not tags.get(k)]
        if absent:
            return f"{check['path']} has no value for {', '.join(absent)}"
    elif "starts_with" in check:
        # Azure resource IDs are not case-sensitive.
        if not isinstance(found, str) or not found.lower().startswith(check["starts_with"].lower()):
            return f"{check['path']} does not start with the expected scope"
    elif "all" in check:
        reasons = [r for part in check["all"] if (r := explain(part, doc))]
        if reasons:
            return reasons[0]
    elif "any" in check:
        if not isinstance(found, list) or not any(explain(check["any"], item) is None for item in found):
            return f"no item in {check['path']} matches every condition"
    elif "every" in check:
        if not isinstance(found, list) or not found or not all(explain(check["every"], item) is None for item in found):
            return f"not every item in {check['path']} matches every condition"
    else:
        raise ValueError(f"check has no test: {check}")
    return None


def holds(check, doc):
    return explain(check, doc) is None


def fill(spec, resource):
    """Put the deployed resource ID where the mapping says {resource}, its name
    where it says {name} and its resource group ID where it says {group}."""
    if isinstance(spec, dict):
        return {key: fill(item, resource) for key, item in spec.items()}
    if isinstance(spec, list):
        return [fill(item, resource) for item in spec]
    if not isinstance(spec, str):
        return spec
    group = resource.split("/providers/")[0]
    return spec.replace("{resource}", resource).replace("{name}", resource.rsplit("/", 1)[-1]).replace("{group}", group)


def dns_reason(check, doc, get):
    """None when each named A record holds only addresses of the approved private
    endpoint's network interface, otherwise why not. The record sets are read from
    the zone in the same resource group, not resolved from a client."""
    connections = value(doc, check.get("path", ""))
    if not isinstance(connections, list):
        return "no private endpoint connections to read"
    endpoints = [
        c["properties"]["privateEndpoint"]["id"]
        for c in connections
        if value(c, "properties.privateLinkServiceConnectionState.status") == "Approved"
        and value(c, "properties.privateEndpoint.id") is not MISSING
    ]
    if not endpoints:
        return "no approved private endpoint connection"
    addresses = set()
    for endpoint in endpoints:
        for nic in value(get(endpoint, NETWORK_API), "properties.networkInterfaces") or []:
            for config in value(get(nic["id"], NETWORK_API), "properties.ipConfigurations") or []:
                addresses.add(config.get("properties", {}).get("privateIPAddress"))
    addresses.discard(None)
    if not addresses:
        return "the private endpoint has no network interface address"
    zone = check["private_dns"]["zone"]
    for record in check["private_dns"]["records"]:
        recordset = get(f"{zone}/A/{record}", DNS_API)
        found = {a.get("ipv4Address") for a in value(recordset, "properties.aRecords") or []}
        if not found:
            return f"private DNS record {record} has no address"
        if not found <= addresses:
            return f"private DNS record {record} points at an address that is not the private endpoint's"
    return None


def results(spec, standard, get):
    """{requirement: outcome}. get(read, api_version) returns the ARM document."""
    found = {}
    cache = {}
    for check in spec["checks"]:
        rid = check["requirement"]
        key = (check.get("read", ""), check.get("api_version", spec.get("api_version")))
        if key not in cache:
            cache[key] = get(*key)
        if "private_dns" in check:
            reason = dns_reason(check, cache[key], get)
        else:
            reason = explain(check, cache[key])
        if reason and not found.get(rid, "").startswith("failed"):
            found[rid] = f"failed: {reason}"
        found.setdefault(rid, "passed")
    for rid, why in spec.get("not_checked", {}).items():
        found.setdefault(rid, f"not checked as built: {why}")
    for rid in uncovered(spec, standard):
        found[rid] = "not checked as built: no check written"
    for rid, note in spec.get("notes", {}).items():
        if found.get(rid) == "passed":
            found[rid] = f"passed ({note})"
    return {rid: found[rid] for rid in sorted(found)}


def uncovered(spec, standard):
    named = {c["requirement"] for c in spec["checks"]} | set(spec.get("not_checked", {}))
    return sorted(r["id"] for r in requirements(standard) if r["id"] not in named)


def safe(text):
    if UNSAFE.search(text):
        raise ValueError("evidence would hold an Azure ID or GUID")
    return text


def run(command, cwd=None):
    done = subprocess.run(command, cwd=cwd, capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"{command[0]} failed: {done.stderr.strip()[:300]}")
    return done.stdout


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("service")
    parser.add_argument("--terraform-dir", required=True, type=Path)
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args()

    spec = yaml.safe_load((ROOT / f"infra/tests/azure/{args.service}/as-built.yaml").read_text())
    standard = yaml.safe_load((ROOT / spec["standard"]).read_text())
    outputs = json.loads(run(["terraform", "output", "-json"], cwd=args.terraform_dir))
    resource = outputs[spec["resource_output"]]["value"]

    def get(read, api_version):
        path = read if read.startswith("/subscriptions/") else f"{resource}{read}"
        url = f"https://management.azure.com{path}?api-version={api_version}"
        return json.loads(run(["az", "rest", "--method", "get", "--url", url]))

    found = results(fill(spec, resource), standard, get)
    commit = run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT).strip()
    lines = [
        f"# As-built evidence: {args.service}",
        "",
        f"- Date: {datetime.date.today().isoformat()}",
        f"- Commit: {commit}",
        f"- Standard: {spec['standard']}",
        "",
        "| Requirement | Outcome |",
        "| --- | --- |",
        *[f"| {rid} | {outcome} |" for rid, outcome in found.items()],
        "",
    ]
    text = safe("\n".join(lines))
    if args.evidence:
        args.evidence.write_text(text)
    print(text)
    return 1 if any(o.startswith("failed") for o in found.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
