import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_links import anchors  # noqa: E402
from check_reviews import due, report  # noqa: E402
from repo_docs import schema_errors  # noqa: E402


def test_anchors_match_github_style():
    text = "# A & B\n## `code` [link](x.md)\n## Same\n## Same\n```\n# not a heading\n```\n"
    assert anchors(text) == {"a--b", "code-link", "same", "same-1"}


def test_only_arrived_reviews_are_due():
    docs = [
        ("old.md", {"review_by": "2026-01-01", "sources_checked": None}),
        ("new.md", {"review_by": "2027-01-01", "sources_checked": "2026-12-08"}),
    ]
    rows = due(docs, "2026-06-01")
    assert [row[1] for row in rows] == ["old.md"]
    assert "never" in report(rows)
    assert report([]) == ""


def test_requirement_without_trace_or_gap_is_rejected():
    register = {
        "version": 1,
        "slice": "ACR",
        "requirements": [
            {"id": "ACR-REQ-001", "statement": "It shall.", "status": "proposed", "source": "x"}
        ],
    }
    assert schema_errors(register, "requirements.schema.json", "r")
