"""EH-STD-011 approvals must not live in this directory.

An approved removal names an approver and a change record, and belongs with the
change record in the adopting organisation, not in a policy folder that anyone
can edit. Inline fixtures in *_test.rego are allowed because they are not JSON
or YAML data files.
"""

from pathlib import Path

POLICY = Path(__file__).resolve().parents[2]
KEY = "eventhubs_approved_removals"
# Exempt a fixture file only by exact path relative to infra/policy-as-code.
EXEMPT: set[str] = set()


def test_no_data_file_defines_approved_removals():
    found = []
    for path in POLICY.rglob("*"):
        if path.suffix not in {".json", ".yaml", ".yml"} or not path.is_file():
            continue
        if ".terraform" in path.parts or ".venv" in path.parts:
            continue
        relative = path.relative_to(POLICY).as_posix()
        if relative in EXEMPT:
            continue
        if KEY in path.read_text(encoding="utf-8", errors="ignore"):
            found.append(relative)
    assert found == [], f"{KEY} must live outside infra/policy-as-code: {found}"
