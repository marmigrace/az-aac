"""Check source gaps offline, including the direction of each association."""

import datetime
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_source_inventory import compare, inventory

TODAY = datetime.date(2026, 12, 13)
PAGE = "https://learn.microsoft.com/azure/example"
DOC = "docs/different.md"
FACTS = "sources/claims/one.yaml"


def write(root, name, data):
    path = root / name
    path.parent.mkdir(exist_ok=True, parents=True)
    path.write_text(data if isinstance(data, str) else yaml.safe_dump(data), encoding="utf-8")


def fixture(root):
    write(root, DOC, f"[link]({PAGE}#limits)")
    write(root, FACTS, {
        "document": DOC, "unverified": ["Check the tier."],
        "claims": [{"id": "C1", "claim": "For Standard.", "quote": "Premium only.", "url": PAGE}],
    })
    return {"source_domains": ["learn.microsoft.com"], "sources": [], "candidates": [
        {"url": PAGE, "checked_on": "2026-12-10", "cited_in": [DOC, FACTS]},
    ]}


def read(root, register):
    write(root, "sources/registry.yaml", register)
    before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    report = inventory(root, TODAY)
    assert before == {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
    return report


def test_matching_candidate_is_neither_approved_nor_verified(tmp_path):
    result = read(tmp_path, fixture(tmp_path))
    assert not result["findings"]
    assert result["documents"] == {DOC: FACTS}
    counts = result["counts"]
    assert counts["mapped"] == counts["unchecked"] == counts["unverified_notes"] == 1
    assert counts["candidates"] == 1 and counts["listed_sources"] == 0


def test_duplicate_across_lists_stale_and_incorrect_cited_in(tmp_path):
    registry = fixture(tmp_path)
    registry["sources"].append({
        "url": "https://LEARN.microsoft.com/en-us/azure/example/?view=test#section",
        "approved_by": "reviewer", "approved_on": "2026-06-13", "review_by": "2026-12-13",
        "cited_in": ["docs/wrong.md", "gone.md"],
    })
    write(tmp_path, "docs/wrong.md", "No source.")
    registry["candidates"][0]["cited_in"] = [FACTS]
    findings = read(tmp_path, registry)["findings"]
    assert any(PAGE in s for s in findings["duplicate_url"])
    assert any(PAGE in s for s in findings["review_due"])
    assert any(DOC in s for s in findings["missing_cited_in"])
    assert len(findings["wrong_cited_in"]) == 2


def test_unmatched_and_missing_pages_are_visible_and_regressions_use_identities(tmp_path):
    registry = fixture(tmp_path)
    write(tmp_path, "architecture/other.md", PAGE + "-a")
    base = read(tmp_path, registry)
    assert base["unmatched"] == ["architecture/other.md"]
    assert any(PAGE + "-a" in s for s in base["findings"]["unregistered"])
    write(tmp_path, "architecture/other.md", PAGE + "-b")
    head = read(tmp_path, registry)
    diff = compare(base, head)
    assert PAGE + "-b" in str(diff["new"])
    assert PAGE + "-a" in str(diff["resolved"])
    assert compare(head, head)["new"] == {}


def test_ambiguous_and_missing_files_counted_once(tmp_path):
    registry = fixture(tmp_path)
    write(tmp_path, "sources/claims/again.yml", (tmp_path / FACTS).read_text())
    write(tmp_path, "sources/claims/missing.yaml", (tmp_path / FACTS).read_text().replace(DOC, "gone.md"))
    write(tmp_path, "sources/claims/bad.yaml", "document: [")
    result = read(tmp_path, registry)
    counts = result["counts"]
    assert counts["mapped"] == 0 and counts["ambiguous"] == 2
    assert counts["missing"] == counts["malformed"] == 1
    assert counts["unchecked"] == 3 and counts["files"] == 4
    assert DOC in str(result["findings"]["ambiguous"])


@pytest.mark.parametrize("review", ["not-a-date", None])
def test_invalid_approval_dates_and_untrusted_paths_stay_visible(tmp_path, review):
    registry = fixture(tmp_path)
    registry["sources"] = [dict(registry["candidates"].pop(), review_by=review,
                                cited_in=["../outside.md", FACTS, DOC])]
    result = read(tmp_path, registry)
    assert result["findings"]["invalid_review"]
    assert result["findings"]["wrong_cited_in"]


def test_removed_ownership_is_new_even_if_the_page_is_registered(tmp_path):
    registry = fixture(tmp_path)
    before = read(tmp_path, registry)
    write(tmp_path, "docs/extra.md", PAGE)
    registry["candidates"][0]["cited_in"].append("docs/extra.md")
    after = read(tmp_path, registry)
    assert compare(before, after)["new"]["unmatched"] == ["docs/extra.md"]


def test_unsafe_facts_filename_cannot_break_inventory(tmp_path):
    registry = fixture(tmp_path)
    write(tmp_path, "sources/claims/a:b.yaml", "claims: []")
    assert read(tmp_path, registry)["counts"]["malformed"] == 1


def test_a_checked_candidate_cannot_supply_missing_approval_metadata(tmp_path):
    registry = fixture(tmp_path)
    registry["sources"] = [dict(registry["candidates"].pop(), review_by="2027-06-13")]
    assert PAGE in read(tmp_path, registry)["findings"]["incomplete_approval"]


def test_comparison_fails_on_new_ambiguity_only(tmp_path, monkeypatch, capsys):
    import check_source_inventory as audit

    base, head = tmp_path / "base", tmp_path / "head"
    for root in [base, head]:
        read(root, fixture(root))
    monkeypatch.setattr(sys, "argv", [
        "check_source_inventory.py", "--as-of", TODAY.isoformat(),
        "--root", str(head), "--baseline", str(base),
    ])
    assert audit.main() == 0
    write(head, "sources/claims/second.yaml", (head / FACTS).read_text())
    assert audit.main() == 1
    assert "ambiguous ownership" in capsys.readouterr().out
