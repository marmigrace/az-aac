"""Warn when a service changed after its last Azure proof.

A resource row with `azure_proof` says the standard, module and kit were proved
in Azure on `azure_proof.date`. A later change to any of them means the proof
covers an older version. For each such row this check prints what changed and
when. It checks three things per row:

- the standard (`standard:` and the generated page with the same name, `.md`),
- the module (`module:`),
- the kit (`infra/tests/azure/<kit>/`, without the `evidence-*.md` files,
  because new evidence is not a change to what was proved).

Same-day rule: a change is stale only if its commit date is strictly after the
proof date. A change on the proof day counts as part of the proved version.

This check warns and exits 0 until the Azure proof work in issues 39 and 40 is
finished. Then change `main` to exit 1. It reads git history, so it skips with
a message in a shallow clone, where every file looks changed at the tip.
"""

import subprocess
from pathlib import Path

from repo_docs import ROOT, load_yaml

REGISTER = "architecture/resource-coverage.yaml"


def last_change(root, paths, exclude=()):
    """Return (date, short hash, subject) of the last commit touching paths, or None."""
    command = ["git", "log", "-1", "--format=%cs %h %s", "--", *paths,
               *[f":(exclude,glob){path}" for path in exclude]]
    out = subprocess.run(command, cwd=root, capture_output=True, text=True, check=True).stdout
    return tuple(out.strip().split(" ", 2)) if out.strip() else None


def watched(row):
    """Yield (label, paths, excluded paths) for what the row's proof covers."""
    if row.get("standard"):
        standard = Path(row["standard"])
        yield "standard", [row["standard"], str(standard.with_suffix(".md"))], ()
    if row.get("module"):
        yield "module", [row["module"]], ()
    if row.get("kit"):
        kit = f"infra/tests/azure/{row['kit']}"
        yield "kit", [kit], [f"{kit}/evidence-*.md"]


def stale(register, root):
    found = []
    for row in register["resources"]:
        proof = row.get("azure_proof")
        if not proof:
            continue
        for label, paths, exclude in watched(row):
            change = last_change(root, paths, exclude)
            if change and change[0] > proof["date"]:
                date, commit, subject = change
                found.append(
                    f"{row['name']}: {label} changed on {date} ({commit} {subject}), "
                    f"after the Azure proof dated {proof['date']}"
                )
    return found


def is_shallow(root):
    out = subprocess.run(["git", "rev-parse", "--is-shallow-repository"], cwd=root,
                         capture_output=True, text=True, check=True).stdout
    return out.strip() == "true"


def main():
    if is_shallow(ROOT):
        print("stale proof: SKIPPED, this is a shallow clone and has no history to compare")
        return
    found = stale(load_yaml(ROOT / REGISTER), ROOT)
    for line in found:
        print(f"WARN {line}")
    print(f"stale proof: {'WARN, ' + str(len(found)) + ' change(s) after proof' if found else 'OK'}")


if __name__ == "__main__":
    main()
