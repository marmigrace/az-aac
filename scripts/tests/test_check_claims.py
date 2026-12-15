import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


import check_claims as checker


class QuoteTests(unittest.TestCase):
    def test_page_text_is_the_readable_text_of_the_page(self):
        from check_claims import page_text

        html = (
            "<head><script>var hidden = 1;</script></head><body><p>Zone redundancy is\n"
            "  <a href='x'>not supported</a> on the user&#8217;s Burstable tier.</p></body>"
        )

        self.assertEqual(
            page_text(html),
            "Zone redundancy is not supported on the user's Burstable tier.",
        )

    def test_a_quote_must_be_on_its_page(self):
        from check_claims import errors

        pages = {"https://learn.microsoft.com/a": "<p>The <a href='y'>limit</a> is 5, per region.</p>"}
        claims = [
            {"id": "C1", "url": "https://learn.microsoft.com/a", "quote": "The [limit](y) is 5, per region."},
            {"id": "C2", "url": "https://learn.microsoft.com/a", "quote": "The limit is 50."},
            {"id": "C3", "url": "https://learn.microsoft.com/gone", "quote": "Anything."},
        ]
        self.assertEqual(
            errors(claims, "", pages.get),
            ["C2: quote not found on https://learn.microsoft.com/a", "C3: could not read https://learn.microsoft.com/gone"],
        )

    def test_every_learn_link_in_the_document_needs_a_claim(self):
        from check_claims import errors

        claims = [{"id": "C1", "url": "https://learn.microsoft.com/azure/a", "quote": "Yes."}]
        document = (
            "[a](https://learn.microsoft.com/en-us/azure/a#limits) "
            "and [b](https://learn.microsoft.com/azure/b)."
        )
        self.assertEqual(
            errors(claims, document, lambda url: "Yes."),
            ["no claim for https://learn.microsoft.com/azure/b"],
        )

    def test_a_well_architected_code_link_is_a_label_not_a_claim(self):
        from check_claims import errors

        document = (
            "[SE:06](https://learn.microsoft.com/azure/well-architected/security/networking) "
            "[networking](https://learn.microsoft.com/azure/well-architected/security/networking2)"
        )
        self.assertEqual(
            errors([], document, lambda url: ""),
            ["no claim for https://learn.microsoft.com/azure/well-architected/security/networking2"],
        )

    def test_a_document_without_a_facts_file_fails(self):
        import tempfile

        from check_claims import check_document

        with tempfile.TemporaryDirectory() as folder:
            self.assertEqual(
                check_document("architecture/patterns/data/x.md", Path(folder), str),
                ["architecture/patterns/data/x.md: no facts file declares this document"],
            )


class ScheduledScanTests(unittest.TestCase):
    def test_scan_names_each_document_whose_page_no_longer_matches(self):
        import tempfile

        from check_claims import scan

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "sources/claims").mkdir(parents=True)
            (root / "architecture/patterns").mkdir(parents=True)
            for stem, quote in (("kept", "Limit is 5."), ("moved", "Limit is 50.")):
                (root / f"architecture/patterns/{stem}.md").write_text("Text.", encoding="utf-8")
                (root / f"sources/claims/{stem}.yaml").write_text(
                    f"document: architecture/patterns/{stem}.md\nclaims:\n  - id: C1\n    claim: Limit.\n    url: https://learn.microsoft.com/a\n    quote: {quote}\n",
                    encoding="utf-8",
                )
            found = scan(root, lambda url: "<p>Limit is 5.</p>")

        self.assertEqual(
            found,
            {"architecture/patterns/moved.md": ["sources/claims/moved.yaml: C1: quote not found on https://learn.microsoft.com/a"]},
        )

    def test_a_report_names_the_document_and_every_page_for_a_person_to_read(self):
        import tempfile

        from check_claims import write_reports

        found = {"architecture/patterns/moved.md": ["C1: quote not found on https://learn.microsoft.com/a"]}
        with tempfile.TemporaryDirectory() as folder:
            write_reports(found, Path(folder))
            text = next(Path(folder).glob("*.md")).read_text(encoding="utf-8")

        self.assertIn("architecture/patterns/moved.md", text)
        self.assertIn("C1: quote not found on https://learn.microsoft.com/a", text)
        self.assertIn("A person updates the document", text)


URL = "https://learn.microsoft.com/azure/test"
ROW = {"id": "C1", "url": URL, "claim": "The limit is five.", "quote": "Limit is 5."}


def write(root, name, text):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def facts(root, name, target, rows=None):
    return write(root, f"sources/claims/{name}.yaml", yaml.safe_dump(
        {"document": target, "claims": [ROW] if rows is None else rows}
    ))


def test_no_cross_match_or_filename_fallback(tmp_path):
    owner = "architecture/standards/one.md"
    other = "architecture/patterns/one.md"
    for path in (owner, other):
        write(tmp_path, path, URL)
    facts(tmp_path, "one", owner)
    fetch = Mock(return_value="Limit is 5.")
    assert checker.scan(tmp_path, fetch) == {}
    fetch.assert_called_once_with(URL)
    assert "no facts file" in checker.check_document(other, tmp_path, fetch)[0]
    assert fetch.call_count == 1


def test_docs_and_unrelated_filenames_use_the_declared_path(tmp_path):
    doc = "docs/domain/review.md"
    write(tmp_path, doc, URL)
    facts(tmp_path, "other-name", doc)
    fetch = Mock(return_value="<p>Limit is 5.</p>")
    assert checker.check_document(doc, tmp_path, fetch) == []
    assert checker.scan(tmp_path, fetch) == {}
    assert fetch.call_count == 2


@pytest.mark.parametrize("target", [
    "../escape.md", "/outside.md", "docs/../other.md", "C:/docs/x.md", "docs\\x.md",
    "docs//alias.md", "docs/bad`name.md", "docs/bad\npath.md", "docs/bad.yaml", None,
])
def test_invalid_target_never_fetches(tmp_path, target):
    facts(tmp_path, "bad", target)
    fetch = Mock()
    assert "sources/claims/bad.yaml" in checker.scan(tmp_path, fetch)
    fetch.assert_not_called()


def test_symlink_cannot_read_outside(tmp_path):
    root = tmp_path / "repo"
    facts(root, "bad", "alias.md")
    (root / "alias.md").symlink_to(write(tmp_path, "outside.md", URL))
    fetch = Mock()
    assert checker.scan(root, fetch)
    assert checker.check_document("alias.md", root, fetch)
    fetch.assert_not_called()


def test_missing_target_and_bad_yaml_do_not_hide_a_later_failure(tmp_path):
    facts(tmp_path, "a", "docs/absent.md")
    write(tmp_path, "sources/claims/b.yaml", "document: [")
    write(tmp_path, "docs/ok.md", URL)
    facts(tmp_path, "c", "docs/ok.md")
    fetch = Mock(return_value="changed")
    found = checker.scan(tmp_path, fetch)
    assert set(found) == {"docs/absent.md", "sources/claims/b.yaml", "docs/ok.md"}
    assert "missing" in str(found["docs/absent.md"])
    fetch.assert_called_once_with(URL)


@pytest.mark.parametrize("second", [[ROW], [None]])
def test_duplicate_ownership_blocks_both_paths_even_with_bad_rows(tmp_path, second):
    doc = "architecture/a.md"
    write(tmp_path, doc, URL)
    facts(tmp_path, "a", doc)
    facts(tmp_path, "b", doc, second)
    fetch = Mock()
    for issues in [checker.scan(tmp_path, fetch)[doc], checker.check_document(doc, tmp_path, fetch)]:
        assert "ambiguous" in str(issues) and "a.yaml" in str(issues) and "b.yaml" in str(issues)
    fetch.assert_not_called()


@pytest.mark.parametrize("data", [
    "claims: []", "document: x.md\ndocument: y.md\nclaims: []", "[]",
    "document: x.md\nclaims: null", "document: x.md\nclaims: [false]",
    yaml.safe_dump({"document": "x.md", "claims": [ROW, ROW]}),
    yaml.safe_dump({"document": "x.md", "claims": [dict(ROW, quote="...")]}),
])
def test_malformed_file_fails_closed(tmp_path, data):
    write(tmp_path, "x.md", URL)
    write(tmp_path, "sources/claims/x.yaml", data)
    fetch = Mock()
    assert checker.scan(tmp_path, fetch)
    fetch.assert_not_called()


@pytest.mark.parametrize("quote,body", [
    ("Limit is 5.", "Limit is 50."), ("1.5", "15"), ("15", "1.5"),
    ("Limit is 5", "Limit is 5.5"), ("allowed", "disallowed"),
])
def test_changed_words_and_numeric_values_do_not_match(quote, body):
    assert checker.errors([dict(ROW, quote=quote)], "", lambda url: body)


def test_quotes_are_not_semantic_or_tier_approval():
    claim = dict(ROW, claim="Basic supports this feature.", quote="Available on Premium.")
    assert checker.errors([claim], "", lambda url: "Available on Premium.") == []
    assert "could not read" in str(checker.errors([claim], "", Mock(side_effect=TimeoutError)))
    fetch = Mock()
    assert "unsupported" in str(checker.errors([dict(ROW, url="file:///bad")], "", fetch))
    fetch.assert_not_called()


def test_two_failing_pages_write_stable_distinct_flat_reports(tmp_path, monkeypatch):
    docs = ["architecture/one/x.md", "docs/one/x.md"]
    for n, doc in enumerate(docs):
        write(tmp_path, doc, URL)
        facts(tmp_path, str(n), doc)
    directory = tmp_path / "reports"
    monkeypatch.setattr(checker, "ROOT", tmp_path)
    monkeypatch.setattr(checker, "download", lambda url: None)
    monkeypatch.setattr(sys, "argv", ["check_claims.py", "--all", str(directory)])
    with pytest.raises(SystemExit) as stopped:
        checker.main()
    assert stopped.value.code == 1
    bodies = {p.name: p.read_text() for p in directory.glob("*.md")}
    assert len(bodies) == 2
    for doc in docs:
        body, = [text for text in bodies.values() if text.startswith(f"A page cited by `{doc}`")]
        assert "C1" in body and "could not read" in body and "no longer supports" not in body
    checker.write_reports(dict(reversed(list(checker.scan(tmp_path, lambda url: None).items()))), directory)
    assert {p.name: p.read_text() for p in directory.glob("*.md")} == bodies


def test_workflow_distinguishes_success_from_output_failure(tmp_path, monkeypatch):
    write(tmp_path, "doc.md", URL)
    facts(tmp_path, "a", "doc.md")
    monkeypatch.setattr(checker, "ROOT", tmp_path)
    monkeypatch.setattr(checker, "download", lambda url: ROW["quote"])
    for name, code in [("reports", 0), ("doc.md", 2)]:
        monkeypatch.setattr(sys, "argv", ["check_claims.py", "--all", str(tmp_path / name)])
        with pytest.raises(SystemExit) as stopped:
            checker.main()
        assert stopped.value.code == code


@pytest.mark.parametrize("quote,body", [
    ("Budget is 5.", "Budget is 5%."), (".5", "5"), (".NET", "net"), ("5", "5/8"), ("5", ".5"), ("5", "1/5"),
])
def test_a_match_keeps_the_significant_punctuation(quote, body):
    assert not checker.quote_matches(quote, body)


def test_link_query_with_dollar_is_still_a_citation():
    assert checker.missing_claims([], URL + "?$filter=label") == [URL]


@pytest.mark.parametrize("existing", ["old", "symlink", "loop"])
def test_bulk_refuses_stale_reports_and_output_links_before_fetch(tmp_path, monkeypatch, existing):
    write(tmp_path, "doc.md", URL)
    facts(tmp_path, "a", "doc.md")
    reports = tmp_path / "reports"
    if existing == "old":
        write(tmp_path, "reports/stale.md", "Old issue")
    else:
        reports.symlink_to(tmp_path if existing == "symlink" else reports)
    fetch = Mock(return_value="changed")
    monkeypatch.setattr(checker, "ROOT", tmp_path)
    monkeypatch.setattr(checker, "download", fetch)
    monkeypatch.setattr(sys, "argv", ["check_claims.py", "--all", str(reports)])
    with pytest.raises(SystemExit) as stopped:
        checker.main()
    assert stopped.value.code == 2
    fetch.assert_not_called()


def test_success_receipt_matches_resource_standard_workflow(tmp_path, monkeypatch, capsys):
    write(tmp_path, "doc.md", URL)
    facts(tmp_path, "first", "doc.md")
    monkeypatch.setattr(checker, "ROOT", tmp_path)
    monkeypatch.setattr(checker, "download", lambda url: ROW["quote"])
    monkeypatch.setattr(sys, "argv", ["check_claims.py", "doc.md"])
    with pytest.raises(SystemExit) as stopped:
        checker.main()
    assert stopped.value.code == 0
    assert capsys.readouterr().out == "claims: OK\n"


def test_rendered_code_and_bold_keep_words_and_punctuation():
    html = "<p>Use the <code>item</code> group on <b>Premium</b>.</p>"
    row = dict(ROW, quote="Use the `item` group on **Premium**.")
    assert checker.errors([row], "", lambda url: html) == []


def test_inline_tags_cannot_change_a_value_or_hide_real_punctuation():
    html = "<p>Limit is <b>5</b>.5</p><p>Use <code>a</code>, then <em>b</em>.</p>"
    assert not checker.quote_matches(ROW["quote"], checker.page_text(html))
    assert checker.quote_matches("Use `a`, then **b**.", checker.page_text(html))


def test_report_identifies_facts_file_when_the_name_differs(tmp_path):
    write(tmp_path, "docs/one.md", URL)
    facts(tmp_path, "not-one", "docs/one.md")
    found = checker.scan(tmp_path, lambda url: None)
    assert "sources/claims/not-one.yaml" in str(found["docs/one.md"])


def test_independent_review_still_needed_when_only_the_premium_quote_matches():
    quote = "Private endpoints require Premium-tier namespaces."
    row = dict(ROW, quote=quote, claim="Use a private endpoint on Standard.")
    assert checker.quotation_state(row, lambda url: quote) == "matched"
    assert checker.quotation_state(row, lambda url: "Other text") == "not_found"
    assert checker.quotation_state(row, lambda url: None) == "unreadable"
    assert checker.quotation_state(dict(row, url="file:///bad"), Mock()) == "unsupported"
