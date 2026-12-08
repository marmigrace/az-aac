import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def register(**row):
    base = {
        "id": "VNET-MS-001",
        "pillar": "security",
        "section": "checklist",
        "summary": "Filter traffic.",
        "answer": "in-code",
        "evidence": ["real.txt"],
    }
    return {
        "service": "Virtual Network",
        "source_url": "https://learn.microsoft.com/azure/x",
        "sources_checked": "2026-12-08",
        "review_by": "2027-06-08",
        "requirement_register": "architecture/requirements/vnet.yaml",
        "recommendations": [{**base, **row}],
    }


def errors(tmp_path, data, known=("VNET-REQ-001",)):
    from check_recommendations import row_errors

    (tmp_path / "real.txt").write_text("x")
    return row_errors(data, set(known), tmp_path)


def test_a_complete_row_has_no_errors(tmp_path):
    assert errors(tmp_path, register(requirements=["VNET-REQ-001"])) == []


def test_missing_evidence_file(tmp_path):
    assert errors(tmp_path, register(evidence=["gone.txt"])) == [
        "VNET-MS-001: evidence not found: gone.txt"
    ]


def test_covered_row_needs_evidence(tmp_path):
    assert errors(tmp_path, register(evidence=[])) == ["VNET-MS-001: in-code needs evidence"]


def test_uncovered_row_needs_a_note(tmp_path):
    assert errors(tmp_path, register(answer="not-covered", evidence=[])) == [
        "VNET-MS-001: not-covered needs a note"
    ]


def test_unknown_requirement(tmp_path):
    assert errors(tmp_path, register(requirements=["VNET-REQ-999"])) == [
        "VNET-MS-001: unknown requirement VNET-REQ-999"
    ]


def test_repeated_id(tmp_path):
    data = register()
    data["recommendations"] *= 2
    assert errors(tmp_path, data) == ["VNET-MS-001: repeated id"]


def test_table_links_evidence_and_lists_our_own_requirements():
    from check_recommendations import render

    text = render(register(requirements=["VNET-REQ-001"]), {"VNET-REQ-001", "VNET-REQ-002"})
    assert "[real.txt](../../real.txt)" in text
    assert "1 in code, 0 for you to do, 0 not covered" in text
    own = text.split("## Requirements not taken from this guide")[1]
    assert "VNET-REQ-002" in own and "VNET-REQ-001" not in own


def test_a_pipe_in_text_does_not_break_the_table():
    from check_recommendations import render

    assert r"a \| b" in render(register(summary="a | b"), set())


def test_a_service_without_a_requirement_register_has_no_requirement_section():
    from check_recommendations import render

    data = register()
    del data["requirement_register"]
    assert "Requirements not taken" not in render(data, set())


def test_a_service_without_a_service_guide_says_so():
    from check_recommendations import render

    data = register()
    data["service_guide"] = False
    data["other_sources"] = ["https://learn.microsoft.com/azure/y"]
    text = render(data, set())
    assert "no Well-Architected service guide" in text
    assert "https://learn.microsoft.com/azure/y" in text
