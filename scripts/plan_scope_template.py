"""Write a plan scope template that lists today's inventory gaps for one kit. It accepts none of them.

    python3 scripts/plan_scope_template.py <kit> > /private/path/scope.json
    python3 scripts/plan_scope_template.py <kit> --accept GROUP [GROUP ...]

The template leaves accepted_gaps empty and lists the gaps by group under
review_these. The guard refuses a scope file that still has review_these. To
accept a group, run the second form. It prints the exact list to paste into
accepted_gaps. The guard needs every group, so name them all. Then delete
review_these and fill every blank field, including approved_by.

Set AAC_PLAN_EVIDENCE and AAC_PLAN_ARCHIVES to the values the run will use, or
the digest will differ. Exit 2 means the template was written, but the guard will
still hold the kit for the items printed to standard error. Exit 1 prints no
output on standard output.
"""
import json
import subprocess
import sys

import plan_guard as g

GROUPS = ("repository-wide", "workflows", "this-kit", "other-terraform")


def group(gap, folders):
    path = gap.split(":", 1)[0]
    if path.startswith("infra/"):
        return "this-kit" if any(path == f or path.startswith(f + "/") for f in folders) else "other-terraform"
    return "workflows" if path.startswith(".github/") else "repository-wide"


def build(argv):
    service, *rest = argv
    g.require(service in g.DRIFT)
    chosen = None
    if rest:
        chosen = rest[1:]
        g.require(rest[0] == "--accept" and chosen and len(set(chosen)) == len(chosen) and set(chosen) <= set(GROUPS))
    revision = g.revision()
    result = subprocess.run(g.inventory_command(), capture_output=True, stdin=subprocess.DEVNULL)
    data = g.parse(result.stdout)
    g.require(result.returncode in (0, 2) and data["errors"] == [])
    root, modules = g.kit_code(service)
    groups = {name: [x for x in data["gaps"] if group(x, [root, *modules]) == name] for name in GROUPS}
    if chosen:
        return json.dumps([x for x in data["gaps"] if group(x, [root, *modules]) in chosen], indent=2), [], 0
    missing = g.unverified(data, service)
    groups = {name: names for name, names in groups.items() if names}
    notes = [f"{name}: {len(names)} gaps to review. Accepting them lets unverified code run on your machine."
             for name, names in groups.items()]
    notes += ["Held until reviewed: " + item for item in missing]
    scope = {
        "service": service, "group": "", "revision": revision, "subscription_sha256": "",
        "inventory_sha256": g.sha256(result.stdout), "accepted_gaps": [], "review_these": groups,
        "approved_by": "", "change": "", "expires": 0, "operations": [], "targets": {}, "temporary_ids": [],
        "drift_address": "", "prerequisites": [],
    }
    return json.dumps(scope, indent=2), notes, 2 if missing else 0


def main(argv):
    try:
        output, notes, code = build(argv)
    except Exception:
        print("No output. Name one kit, optionally with --accept and group names from: " + ", ".join(GROUPS)
              + ". The checkout must be clean and the inventory must have no errors.", file=sys.stderr)
        return 1
    print(output)
    for note in notes:
        print(note, file=sys.stderr)
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
