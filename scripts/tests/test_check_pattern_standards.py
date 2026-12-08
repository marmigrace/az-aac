import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_pattern_standards as check  # noqa: E402

STANDARD = {
    "musts": [
        {"id": "X-STD-001", "must": "a"},
        {"id": "X-STD-002", "must": "b", "unless": "an approved exception"},
        {"id": "X-STD-003", "must": "c", "replaces": ["X-REQ-001"]},
    ],
    "also_required": [{"id": "X-REQ-002", "statement": "d"}],
}


def pattern(*rows, plain=""):
    table = "\n".join(f"| {i} | {d} | {r} |" for i, d, r in rows)
    return (
        "# P\n\n## Requirement inheritance\n\n"
        f"{plain}\n\n| ID | Disposition | Reason |\n| --- | --- | --- |\n{table}\n\n"
        "## Next\n\n| X-STD-001 | Inherited | outside the section |\n"
    )


COMPLETE = pattern(
    ("X-STD-001", "Inherited", "Module sets it"),
    ("X-STD-002", "Excepted", "Recorded"),
    ("X-REQ-001", "Not applicable", "No such part"),
    plain="Inherited with no further note: X-REQ-002.",
)


def test_complete_record_passes():
    assert check.problems(COMPLETE, STANDARD) == []


def test_missing_line_is_reported():
    text = COMPLETE.replace("| X-STD-001 | Inherited | Module sets it |\n", "")
    assert check.problems(text, STANDARD) == ["X-STD-001: not recorded"]


def test_repeated_and_unknown_ids():
    text = COMPLETE.replace("note: X-REQ-002.", "note: X-REQ-002, X-STD-001, X-STD-099.")
    assert check.problems(text, STANDARD) == [
        "X-STD-001: recorded 2 times",
        "X-STD-099: not in the standard",
    ]


def test_exception_needs_one_the_standard_allows():
    text = COMPLETE.replace(
        "| X-STD-001 | Inherited | Module sets it |", "| X-STD-001 | Excepted | We prefer not |"
    )
    assert check.problems(text, STANDARD) == ["X-STD-001: the standard allows no exception"]


def test_disposition_and_reason():
    text = COMPLETE.replace("| Inherited | Module sets it |", "| Maybe | |")
    assert check.problems(text, STANDARD) == [
        "X-STD-001: disposition must be one of Inherited, Not applicable, Excepted, Not followed",
        "X-STD-001: needs a reason",
    ]


def test_replaced_id_or_new_id_both_count():
    assert check.problems(COMPLETE.replace("X-REQ-001", "X-STD-003"), STANDARD) == []


def test_version_two_standard():
    standard = {"requirements": [{"id": "X-STD-001", "level": "must"}]}
    assert check.problems("# P\n", standard) == ["X-STD-001: not recorded"]


def test_pending_is_a_ratchet():
    found, waiting = check.judge({"a.md": ["X: not recorded"], "b.md": []}, {"a.md", "b.md"})
    assert waiting == ["a.md"]
    assert found == ["b.md: now complete; remove it from PENDING"]
    found, _ = check.judge({"c.md": ["X: not recorded"]}, set())
    assert found == ["c.md: X: not recorded"]


def test_reviewed_wording_passes_until_it_changes():
    reviewed = check.wording(STANDARD)
    assert check.stale(STANDARD, reviewed) == []
    reworded = {**STANDARD, "also_required": [{"id": "X-REQ-002", "statement": "e"}]}
    assert check.stale(reworded, reviewed) == [
        "X-REQ-002: new or reworded since this pattern was reviewed"
    ]


def test_conditions_count_as_wording_but_links_do_not():
    reviewed = check.wording({"musts": [{"id": "X-STD-001", "must": "a"}]})
    linked = {"musts": [{"id": "X-STD-001", "must": "a", "waf": ["SE:01"], "set_by": "infra/x"}]}
    assert check.stale(linked, reviewed) == []
    loosened = {"musts": [{"id": "X-STD-001", "must": "a", "unless": "you like"}]}
    assert len(check.stale(loosened, reviewed)) == 1


def test_a_changed_default_is_reported():
    row = {"id": "X-STD-001", "level": "must", "statement": "a", "default": {"value": 7}}
    reviewed = check.wording({"requirements": [row]})
    changed = {"requirements": [{**row, "default": {"value": 1}}]}
    assert len(check.stale(changed, reviewed)) == 1


def test_never_reviewed_is_one_message():
    assert check.stale(STANDARD, {}) == ["not yet reviewed against the standard's wording"]


def test_a_changed_pass_value_in_verify_is_reported():
    row = {"id": "X-STD-001", "level": "must", "statement": "a", "verify": "version is 1.2"}
    reviewed = check.wording({"requirements": [row]})
    changed = {"requirements": [{**row, "verify": "version is 1.3"}]}
    assert len(check.stale(changed, reviewed)) == 1


def test_only_a_should_may_be_not_followed():
    standard = {"requirements": [{"id": "X-STD-001", "level": "should"}]}
    text = pattern(("X-STD-001", "Not followed", "Costs too much here"))
    assert check.problems(text, standard) == []
    standard["requirements"][0]["level"] = "must"
    assert check.problems(text, standard) == ["X-STD-001: only a should can be Not followed"]


def test_ids_with_digits():
    standard = {"requirements": [{"id": "K8S-STD-001", "level": "must"}]}
    assert check.problems(pattern(("K8S-STD-001", "Inherited", "Set")), standard) == []
