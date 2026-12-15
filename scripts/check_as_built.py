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
import ipaddress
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
ARM_RESOURCE = re.compile(
    r"(/subscriptions/[a-z0-9-]+/resourceGroups/[a-z0-9_()-][a-z0-9_.()-]*)"
    r"/providers/[a-z0-9.]+/[a-z0-9]+/[a-z0-9_()-][a-z0-9_.()-]*",
    re.I,
)
HOSTNAME = re.compile(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]*[a-z0-9])?)*")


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
    parsed = ARM_RESOURCE.fullmatch(resource)
    group = parsed[1] if parsed else ""
    return spec.replace("{resource}", resource).replace("{name}", resource.rsplit("/", 1)[-1]).replace("{group}", group)


def same_id(actual, expected):
    # ARM identifiers are case-insensitive.
    return isinstance(actual, str) and actual.lower() == expected.lower()


def network_id(resource, group, kind):
    prefix = f"{group}/providers/Microsoft.Network/{kind}/"
    return (
        isinstance(resource, str)
        and resource.lower().startswith(prefix.lower())
        and ARM_RESOURCE.fullmatch(resource) is not None
    )


def endpoint_addresses(nic):
    """Group the NIC's assigned IPv4 addresses by the hostnames Azure gives them."""
    configs = value(nic, "properties.ipConfigurations")
    if not isinstance(configs, list) or not configs:
        raise ValueError
    addresses = {}
    for config in configs:
        address = value(config, "properties.privateIPAddress")
        if not isinstance(address, str):
            raise ValueError
        address = ipaddress.ip_address(address)
        if address.version != 4:
            continue
        names = value(config, "properties.privateLinkConnectionProperties.fqdns")
        if not isinstance(names, list) or not names:
            raise ValueError
        for name in names:
            if not isinstance(name, str) or not HOSTNAME.fullmatch(name.lower().removesuffix(".")):
                raise ValueError
            addresses.setdefault(name.lower().removesuffix("."), set()).add(address)
    return addresses


def dns_reason(check, doc, get, resource, service_api):
    """Compare each A record with the same-run endpoint NIC's addresses for that name."""
    primary = ARM_RESOURCE.fullmatch(resource) if isinstance(resource, str) else None
    if not primary:
        return "no valid deployed resource ID for the DNS check"
    group = primary[1]

    zone = value(check, "private_dns.zone")
    records = value(check, "private_dns.records")
    if not network_id(zone, group, "privateDnsZones"):
        return "private DNS zone is outside the resource group or has an invalid ID"
    zone_name = zone.rsplit("/", 1)[-1].lower()
    if not zone_name.startswith("privatelink.") or not HOSTNAME.fullmatch(zone_name):
        return "invalid private DNS zone name"
    hostname_suffixes = {zone_name, zone_name.removeprefix("privatelink.")}
    alias = value(check, "private_dns.hostname_alias_suffix")
    if alias is not MISSING:
        if not isinstance(alias, str) or not HOSTNAME.fullmatch(alias):
            return "invalid private DNS hostname alias suffix"
        hostname_suffixes.add(alias)
    if not isinstance(records, list) or not records or not all(isinstance(record, str) for record in records):
        return "no valid private DNS record names specified"
    if any("{location}" in record for record in records):
        location = value(get("", service_api), "location")
        if not isinstance(location, str) or not re.fullmatch(r"[a-z0-9]+", location):
            return "no valid resource location for regional private DNS records"
        records = [record.replace("{location}", location) for record in records]
    if not all(HOSTNAME.fullmatch(record) for record in records):
        return "invalid private DNS record name"

    connections = value(doc, check.get("path", ""))
    if not isinstance(connections, list):
        return "no private endpoint connections to read"
    endpoints = [
        value(c, "properties.privateEndpoint.id")
        for c in connections
        if value(c, "properties.privateLinkServiceConnectionState.status") == "Approved"
    ]
    if not endpoints:
        return "no approved private endpoint connection"
    endpoint_id = f"{group}/providers/Microsoft.Network/privateEndpoints/pep-{resource.rsplit('/', 1)[-1]}"
    if len(endpoints) != 1 or not same_id(endpoints[0], endpoint_id):
        return "expected one approved connection to the private endpoint of this test kit"
    endpoint = get(endpoints[0], NETWORK_API)
    if not same_id(value(endpoint, "id"), endpoint_id):
        return "could not read the approved private endpoint"
    links = []
    for field in ("privateLinkServiceConnections", "manualPrivateLinkServiceConnections"):
        entries = value(endpoint, f"properties.{field}")
        if entries is not MISSING:
            if not isinstance(entries, list):
                return "the private endpoint connection data is invalid"
            links.extend(entries)
    if len(links) != 1 or not same_id(value(links[0], "properties.privateLinkServiceId"), resource):
        return "the private endpoint does not target the deployed resource"
    interfaces = value(endpoint, "properties.networkInterfaces")
    if not isinstance(interfaces, list) or len(interfaces) != 1:
        return "expected one private endpoint network interface"
    nic_id = value(interfaces[0], "id")
    if not network_id(nic_id, group, "networkInterfaces"):
        return "private endpoint network interface is outside the deployed resource group or has an invalid ID"
    nic = get(nic_id, NETWORK_API)
    linked_endpoint = value(nic, "properties.privateEndpoint.id")
    if not same_id(value(nic, "id"), nic_id) or (
        linked_endpoint is not MISSING and not same_id(linked_endpoint, endpoint_id)
    ):
        return "could not read the approved private endpoint's network interface"
    try:
        addresses = endpoint_addresses(nic)
    except ValueError:
        return "private endpoint network interface address or hostname data is missing or invalid"

    for record in records:
        expected = set().union(*(addresses.get(f"{record}.{suffix}", set()) for suffix in hostname_suffixes))
        if not expected:
            return f"private endpoint has no address for DNS record {record}"
        recordset = get(f"{zone}/A/{record}", DNS_API)
        entries = value(recordset, "properties.aRecords")
        if not isinstance(entries, list) or not entries:
            return f"private DNS record {record} has no address"
        raw_addresses = [value(entry, "ipv4Address") for entry in entries]
        if not all(isinstance(address, str) for address in raw_addresses):
            return f"private DNS record {record} has an invalid address"
        try:
            found = {ipaddress.IPv4Address(address) for address in raw_addresses}
        except ValueError:
            return f"private DNS record {record} has an invalid address"
        if len(found) != len(entries):
            return f"private DNS record {record} has an invalid or duplicate address"
        if found != expected:
            return f"private DNS record {record} does not match the private endpoint's addresses for that name"
    return None


def results(spec, standard, get, *, resource=None):
    """{requirement: outcome}. get(read, api_version) returns the ARM document."""
    found = {}
    cache = {}

    def read(path, version):
        key = (path, version)
        if key not in cache:
            cache[key] = get(*key)
        return cache[key]

    for check in spec["checks"]:
        rid = check["requirement"]
        key = (check.get("read", ""), check.get("api_version", spec.get("api_version")))
        doc = read(*key)
        if doc is MISSING:
            reason = "Azure did not return a readable document"
        elif "private_dns" in check:
            reason = dns_reason(check, doc, read, resource, spec.get("api_version"))
        else:
            reason = explain(check, doc)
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
    parser.add_argument("--registry-only", action="store_true", help="Use the guarded registry kit without an endpoint.")
    args = parser.parse_args()
    if args.registry_only and args.service != "container-registry":
        parser.error("--registry-only applies only to container-registry")

    spec = yaml.safe_load((ROOT / f"infra/tests/azure/{args.service}/as-built.yaml").read_text())
    if args.registry_only:
        spec["checks"] = [check for check in spec["checks"] if check["requirement"] != "ACR-STD-002"]
        spec["not_checked"]["ACR-STD-002"] = "the registry-only kit has no private endpoint"
    standard = yaml.safe_load((ROOT / spec["standard"]).read_text())
    try:
        outputs = json.loads(run(["terraform", "output", "-json"], cwd=args.terraform_dir))
    except ValueError:
        sys.exit("Terraform did not return readable outputs")
    resource = value(outputs, f"{spec['resource_output']}.value")
    if not isinstance(resource, str) or not ARM_RESOURCE.fullmatch(resource):
        sys.exit("Terraform did not return a valid deployed resource ID")

    def get(read, api_version):
        path = read if read.lower().startswith("/subscriptions/") else f"{resource}{read}"
        url = f"https://management.azure.com{path}?api-version={api_version}"
        try:
            return json.loads(run(["az", "rest", "--method", "get", "--url", url]))
        except (SystemExit, ValueError):
            # Raw tool diagnostics can include live resource identifiers and addresses.
            return MISSING

    found = results(fill(spec, resource), standard, get, resource=resource)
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
