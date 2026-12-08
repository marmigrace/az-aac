"""Check that each pattern records every line of its main resource's standard.

It finds a missing, repeated or unknown line, and a requirement that is new or reworded
since the pattern was reviewed. It cannot tell that "Inherited" is true.
Once someone other than the writer has read the pattern against it: --accept <pattern.md>
"""

import hashlib
import json
import re
import sys
from collections import Counter

from repo_docs import ROOT, finish, load_yaml

HEADING = "## Requirement inheritance"
DISPOSITIONS = ("Inherited", "Not applicable", "Excepted", "Not followed")
IDENTIFIER = re.compile(r"[A-Z0-9]+-(?:STD|REQ)-\d+")
# The wording each pattern or module was last reviewed against. Written by --accept.
REVIEWED = ROOT / "scripts/requirements_reviewed.json"
# Fields that change what a pattern must do. Links and evidence do not.
WORDING = ("level", "must", "statement", "when", "verify", "unless", "exception", "default")
# Patterns with no complete record yet. Remove each one as it is written. Never add one.
PENDING = {
    "architecture/patterns/containers/containerapps-standard.md",
    "architecture/patterns/containers/private-acr.md",
    "architecture/patterns/containers/private-aks.md",
    "architecture/patterns/data/blob-standard.md",
    "architecture/patterns/data/private-postgresql-flexible-server.md",
    "architecture/patterns/integration/servicebus-standard.md",
    "architecture/patterns/networking/virtual-network.md",
    "architecture/patterns/security/private-key-vault.md",
}


def records(text):
    """(id, disposition, reason) for everything the inheritance section lists."""
    _, _, rest = text.partition(f"\n{HEADING}\n")
    section = rest.split("\n## ")[0]
    found = []
    for line in section.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and IDENTIFIER.match(cells[0]):
            found.append((IDENTIFIER.match(cells[0])[0], *(cells + ["", ""])[1:3]))
    for listed in re.findall(r"Inherited with no further note:([^.]*)\.", section):
        found += [(name, "Inherited", None) for name in IDENTIFIER.findall(listed)]
    return found


def requirements(standard):
    return standard.get("requirements") or [
        *standard.get("musts", []), *standard.get("also_required", [])
    ]


def wording(standard):
    """{id: fingerprint} of what each requirement asks for."""
    return {
        row["id"]: hashlib.sha256(
            json.dumps(
                {key: row[key] for key in WORDING if key in row}, sort_keys=True, default=str
            ).encode()
        ).hexdigest()[:12]
        for row in requirements(standard)
    }


def stale(standard, reviewed):
    if not reviewed:
        return ["not yet reviewed against the standard's wording"]
    return [
        f"{name}: new or reworded since this pattern was reviewed"
        for name, mark in wording(standard).items()
        if reviewed.get(name) != mark
    ]


def problems(text, standard):
    rows = requirements(standard)
    recorded = records(text)
    count = Counter(name for name, _, _ in recorded)
    found, known = [], {}
    for row in rows:
        names = [row["id"], *row.get("replaces", [])]
        known.update(dict.fromkeys(names, row))
        old = row.get("replaces", [])
        if not count[row["id"]] and not (old and all(count[n] for n in old)):
            found.append(f"{row['id']}: not recorded")
    found += [f"{name}: recorded {n} times" for name, n in count.items() if n > 1]
    for name, disposition, reason in recorded:
        row = known.get(name)
        if row is None:
            found.append(f"{name}: not in the standard")
            continue
        if disposition not in DISPOSITIONS:
            found.append(f"{name}: disposition must be one of {', '.join(DISPOSITIONS)}")
        if disposition == "Not followed" and row.get("level") != "should":
            found.append(f"{name}: only a should can be Not followed")
        if reason == "":
            found.append(f"{name}: needs a reason")
        # Version 1 musts say "unless"; a missing one means no exception is allowed.
        if disposition == "Excepted" and "must" in row and not row.get("unless"):
            found.append(f"{name}: the standard allows no exception")
    return found


def judge(results, pending):
    """(errors, patterns still waiting). A pending pattern that passes is an error."""
    found, waiting = [], []
    for path, issues in results.items():
        if path in pending:
            if issues:
                waiting.append(path)
            else:
                found.append(f"{path}: now complete; remove it from PENDING")
        else:
            found += [f"{path}: {issue}" for issue in issues]
    found += [f"{path}: in PENDING but has no standard" for path in sorted(pending - set(results))]
    return found, waiting


def patterns():
    """(pattern path, its main resource's standard) from the coverage register."""
    standards = {
        data["resource"]: data
        for data in map(load_yaml, sorted((ROOT / "architecture/standards").glob("*.yaml")))
    }
    for row in load_yaml(ROOT / "architecture/resource-coverage.yaml")["resources"]:
        if row["name"] in standards:
            for path in row.get("patterns") or []:
                yield path, standards[row["name"]]


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def accept(paths, reviewed):
    known = dict(patterns())
    for path in paths:
        if path not in known:
            sys.exit(f"{path}: no resource standard covers it in resource-coverage.yaml")
        found = problems(read(path), known[path])
        if found:
            sys.exit("\n".join(f"{path}: {issue}" for issue in found))
        reviewed[path] = wording(known[path])
    REVIEWED.write_text(json.dumps(reviewed, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main():
    reviewed = json.loads(REVIEWED.read_text(encoding="utf-8")) if REVIEWED.exists() else {}
    if sys.argv[1:2] == ["--accept"]:
        accept(sys.argv[2:], reviewed)
    results, changes = {}, []
    for path, standard in patterns():
        results[path] = problems(read(path), standard)
        if path not in PENDING:
            changes += [f"{path}: {issue}" for issue in stale(standard, reviewed.get(path))]
    found, waiting = judge(results, PENDING)
    for path in waiting:
        print(f"NOT CHECKED {path}: {len(results[path])} problem(s), pending")
    print(f"{len(results) - len(waiting)} of {len(results)} patterns with a standard are checked")
    if changes:
        print("Fix each pattern. Someone other than the writer then checks it and runs --accept <pattern.md>")
    finish(found + changes, "pattern standards")


if __name__ == "__main__":
    main()
