"""Flag documents that still say nothing was deployed when the register has an Azure PASS.

A resource row with `azure_proof.result` PASS links an architecture, patterns,
a runbook and a standard. Any of those that still says "Nothing has been
deployed", "Nothing was deployed" or "not tested in Azure" is out of date. Each
hit is a line for a person to reword. This check never edits a file. It scans
every line of a linked document, code blocks included.
"""

import re

from repo_docs import ROOT, finish, load_yaml

REGISTER = "architecture/resource-coverage.yaml"
PHRASES = re.compile(
    r"Nothing (?:has been|was) deployed|not tested in Azure", re.IGNORECASE
)
SINGLE = ("architecture", "standard", "runbook")


def linked(row):
    for key in SINGLE:
        if row.get(key):
            yield row[key]
    yield from row.get("patterns") or []


def stale(register, root):
    found = []
    for row in register["resources"]:
        proof = row.get("azure_proof")
        if not proof or proof.get("result") != "PASS":
            continue
        for path in linked(row):
            file = root / path
            if not file.is_file():
                continue
            for number, line in enumerate(file.read_text(encoding="utf-8").splitlines(), 1):
                for match in PHRASES.finditer(line):
                    found.append(
                        f"{path}:{number}: {match.group(0)} "
                        f"({row['name']} has an Azure PASS dated {proof['date']})"
                    )
    return found


def main():
    finish(stale(load_yaml(ROOT / REGISTER), ROOT), "stale not tested")


if __name__ == "__main__":
    main()
