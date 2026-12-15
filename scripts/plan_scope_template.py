"""Write a plan scope template that lists today's inventory gaps for one kit.

    python3 scripts/plan_scope_template.py <kit> > /private/path/scope.json

It approves nothing. The guard refuses the template until the owner fills every
blank field. Set AAC_PLAN_EVIDENCE and AAC_PLAN_ARCHIVES to the values the run
will use, or the digest will differ. Exit 2 means the template was written, but
the guard will still hold the kit for the items printed to standard error.
"""
import json
import subprocess
import sys

import plan_guard as g


def main(argv):
    if len(argv) != 1 or argv[0] not in g.KITS:
        print("Name one kit: " + ", ".join(sorted(g.KITS)), file=sys.stderr)
        return 1
    try:
        revision = g.revision()
        result = subprocess.run(g.inventory_command(), capture_output=True, stdin=subprocess.DEVNULL)
        data = g.parse(result.stdout)
        g.require(result.returncode in (0, 2) and data["errors"] == [])
    except (ValueError, OSError, KeyError):
        print("No template. The checkout must be clean and the inventory must have no errors.", file=sys.stderr)
        return 1
    print(json.dumps({
        "service": argv[0], "group": "", "revision": revision, "subscription_sha256": "",
        "inventory_sha256": g.sha256(result.stdout), "accepted_gaps": data["gaps"], "approved_by": "",
        "change": "", "expires": 0, "operations": [], "targets": {}, "temporary_ids": [], "drift_address": "",
        "prerequisites": [],
    }, indent=2))
    print(f"{len(data['gaps'])} gaps listed. Accepting them lets unverified code run on your machine.", file=sys.stderr)
    missing = g.unverified(data, argv[0])
    for item in missing:
        print("Held until reviewed: " + item, file=sys.stderr)
    return 2 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
