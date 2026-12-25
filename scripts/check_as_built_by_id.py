"""Check a deployed resource for drift, read by its resource ID.

Read-only. It sends `az rest --method get` only, so the Reader role is enough.
It uses the same as-built mapping and the same checks as scripts/check_as_built.py
but needs no Terraform directory. It writes a pass or fail per requirement and
never an Azure ID or a value it found or expected. A mapping with a private DNS
check is refused, because that check reads beyond the one resource. A resource or
setting that is gone fails its requirements.
A failed requirement, or a read that fails for another reason, gives a non-zero exit.

    python scripts/check_as_built_by_id.py managed-identity --resource-id <ID>
    AAC_RESOURCE_ID=<ID> python scripts/check_as_built_by_id.py managed-identity \
        --as-built my-expected-values.yaml --evidence drift.md

The ID comes from --resource-id or from the AAC_RESOURCE_ID variable, which keeps
it off the command line. The mapping in infra/tests/azure/<service>/as-built.yaml
holds the values of the test deployment (for example the test owner tag). For a
long-lived deployment copy it and put your own values in, then pass --as-built.

Exit code: 0 all checked requirements passed, 1 a requirement failed (drift),
2 the resource could not be read (for example no access) or the input was not valid.
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_as_built import ROOT, UNSAFE, fill, results, safe  # noqa: E402

RESOURCE_ID = re.compile(
    r"^/subscriptions/[0-9a-f-]{36}/resourceGroups/[\w().-]{1,90}/providers/[\w.]+(/[\w.-]+){2,}$",
    re.I,
)
ID_ENV = "AAC_RESOURCE_ID"
NOT_FOUND = re.compile(r"NotFound")


class InputError(Exception):
    """The input is not usable. The message holds no Azure ID."""


def scrub(text, resource):
    """Remove the resource ID, its names, subscription paths and GUIDs, in any case."""
    parts = resource.split("/")
    # The whole ID first, then the resource group and each resource name on their own.
    for found in [resource, *parts[4:5], *parts[8::2]]:
        if found:
            text = re.sub(re.escape(found), "<resource>", text, flags=re.I)
    return UNSAFE.sub("<id>", text)


def reader(resource, az=None):
    """Return get(read, api_version) that reads one ARM document with a GET."""

    def get(read, api_version):
        url = f"https://management.azure.com{resource}{read}?api-version={api_version}"
        done = (az or subprocess.run)(["az", "rest", "--method", "get", "--url", url], capture_output=True, text=True)
        if done.returncode and NOT_FOUND.search(done.stderr):
            return {}  # a resource or setting that is gone is drift: every requirement on it fails
        if done.returncode:
            raise InputError(f"az rest failed for {read or 'the resource'}: {scrub(done.stderr, resource).strip()[:300]}")
        return json.loads(done.stdout)

    return get


def evidence(service, standard_path, found, today, commit):
    lines = [
        f"# Drift check: {service}",
        "",
        f"- Date: {today}",
        f"- Commit: {commit}",
        f"- Standard: {standard_path}",
        "",
        "| Requirement | Outcome |",
        "| --- | --- |",
        *[f"| {rid} | {outcome} |" for rid, outcome in found.items()],
        "",
    ]
    return safe("\n".join(lines))


def check(service, resource, as_built_file, get):
    """Return (spec, found). found is {requirement: outcome}."""
    if not RESOURCE_ID.match(resource):
        raise InputError("the resource ID is not a full Azure resource ID")
    path = as_built_file or ROOT / f"infra/tests/azure/{service}/as-built.yaml"
    if not Path(path).is_file():
        raise InputError(f"no as-built mapping for {service}")
    spec = yaml.safe_load(Path(path).read_text())
    if any("private_dns" in c for c in spec["checks"]):
        # It reads the endpoint, its interface and the DNS zone, beyond the one resource.
        raise InputError("this mapping has a private DNS check, which is not supported by resource ID")
    standard = yaml.safe_load((ROOT / spec["standard"]).read_text())
    found =results(fill(spec, resource), standard, get)
    # The outcomes reach a public issue and run summary, and the reasons quote what was
    # found and expected. Keep only the first word of each.
    return spec, {rid: re.match(r"not checked|passed|failed", outcome)[0] for rid, outcome in found.items()}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("service")
    parser.add_argument("--resource-id", help=f"full resource ID; default is the {ID_ENV} variable")
    parser.add_argument("--as-built", type=Path, help="mapping with your own expected values")
    parser.add_argument("--evidence", type=Path)
    args = parser.parse_args(argv)

    resource = args.resource_id or os.environ.get(ID_ENV, "")
    try:
        if not resource:
            raise InputError(f"give --resource-id or set {ID_ENV}")
        spec, found = check(args.service, resource, args.as_built, reader(resource))
        done = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True)
        text = evidence(args.service, spec["standard"], found, datetime.date.today().isoformat(), done.stdout.strip())
    except (InputError, json.JSONDecodeError) as err:
        print(f"error: {scrub(str(err), resource)}", file=sys.stderr)
        return 2
    except (yaml.YAMLError, KeyError, TypeError, ValueError):
        # Their messages quote the mapping, which may hold private values.
        print("error: the as-built mapping or the evidence is not valid", file=sys.stderr)
        return 2
    if args.evidence:
        args.evidence.write_text(text)
    print(text)
    return 1 if any(o.startswith("failed") for o in found.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
