"""List the modules, runbooks and patterns still waiting for a recorded review.

These are the choices in the Accept review workflow's dropdown. A module on
check_traceability.py's PENDING list is left out, because recording a review of it
would not clear its other problems.

    python scripts/pending_reviews.py          print the list
    python scripts/pending_reviews.py --write  rewrite the dropdown in the workflow
    python scripts/pending_reviews.py --check  warn if the dropdown lags the list
"""

import json
import sys

import check_pattern_standards as pattern_checks
import check_traceability as traceability
from repo_docs import ROOT

WORKFLOW = ROOT / ".github/workflows/accept-review.yml"
BEGIN = "          # BEGIN pending reviews (python scripts/pending_reviews.py --write)"
END = "          # END pending reviews"
# A dropdown cannot be empty. The workflow's allow-list refuses this value.
NOTHING = "nothing-is-pending"


def pending():
    reviewed = json.loads(pattern_checks.REVIEWED.read_text(encoding="utf-8"))
    modules, runbooks = [], []
    for row in traceability.rows():
        module, standard, runbook = row["module"], row["loaded"], row.get("runbook")
        if module in traceability.PENDING:
            continue
        if traceability.module_stale(standard, module, reviewed.get(module)):
            modules.append(module)
        if runbook and runbook not in runbooks and traceability.runbook_stale(
            standard, traceability.text(runbook), reviewed.get(runbook)
        ):
            runbooks.append(runbook)
    patterns = [
        path
        for path, standard in pattern_checks.patterns()
        if path not in pattern_checks.PENDING and pattern_checks.stale(standard, reviewed.get(path))
    ]
    return modules + runbooks + patterns


def markers(lines, path):
    if BEGIN not in lines or END not in lines:
        sys.exit(f"{path}: the BEGIN and END markers for the dropdown are missing")
    return lines.index(BEGIN), lines.index(END)


def write(path=WORKFLOW):
    lines = path.read_text(encoding="utf-8").split("\n")
    start, stop = markers(lines, path)
    options = [f"          - {item}" for item in pending() or [NOTHING]]
    path.write_text("\n".join(lines[: start + 1] + options + lines[stop:]), encoding="utf-8")


def check(path=WORKFLOW):
    """Warn when the dropdown lags the pending list. Only missing markers fail.

    A stale entry is harmless: the workflow checks its target again before use.
    """
    lines = path.read_text(encoding="utf-8").split("\n")
    start, stop = markers(lines, path)
    listed = [line.strip()[2:] for line in lines[start + 1 : stop]]
    wanted = pending() or [NOTHING]
    if listed != wanted:
        print(
            "warning: the Accept review dropdown differs from the pending list.\n"
            f"  dropdown: {', '.join(listed)}\n"
            f"  pending:  {', '.join(wanted)}\n"
            "  Refresh it with: python scripts/pending_reviews.py --write"
        )
    return 0


def main():
    if sys.argv[1:] == ["--write"]:
        write(WORKFLOW)
    elif sys.argv[1:] == ["--check"]:
        check(WORKFLOW)
    elif sys.argv[1:]:
        sys.exit("usage: pending_reviews.py [--write | --check]")
    else:
        print("\n".join(pending()))


if __name__ == "__main__":
    main()
