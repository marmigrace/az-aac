"""List the register rows that have observability requirements.

    python scripts/observability_rows.py

Reads architecture/resource-coverage.yaml and each row's resource standard.
A requirement is an observability requirement when its Well-Architected code
is OE, its topic is monitoring, or its wording mentions diagnostic settings,
logs, alerts, metrics or monitoring. Each output line is the row name, its
standard and the matching requirement ids. A skill that checks observability
calls this script instead of keeping its own list of resources.
"""

import re

from repo_docs import ROOT, load_yaml

REGISTER = "architecture/resource-coverage.yaml"
WORDS = re.compile(r"diagnostic|\blogs?\b|alert|metric|monitor", re.IGNORECASE)


def is_observability(req):
    text = req.get("statement") or req.get("must") or ""
    return (
        any(code.startswith("OE:") for code in req.get("waf", []))
        or req.get("topic") == "monitoring"
        or bool(WORDS.search(text))
    )


def observability_rows(register, root):
    rows = []
    for row in register["resources"]:
        if not row.get("standard"):
            continue
        data = load_yaml(root / row["standard"])
        ids = [r["id"] for r in data.get("requirements") or data.get("musts") or [] if is_observability(r)]
        if ids:
            rows.append({"name": row["name"], "standard": row["standard"], "ids": ids})
    return rows


def main():
    for row in observability_rows(load_yaml(ROOT / REGISTER), ROOT):
        print(f"{row['name']} | {row['standard']} | {', '.join(row['ids'])}")


if __name__ == "__main__":
    main()
