import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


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

        pages = {"https://x/a": "<p>The <a href='y'>limit</a> is 5, per region.</p>"}
        claims = [
            {"id": "C1", "url": "https://x/a", "quote": "The [limit](y) is 5, per region."},
            {"id": "C2", "url": "https://x/a", "quote": "The limit is 50."},
            {"id": "C3", "url": "https://x/gone", "quote": "Anything."},
        ]
        self.assertEqual(
            errors(claims, "", pages.get),
            ["C2: quote not found on https://x/a", "C3: could not read https://x/gone"],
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
                ["architecture/patterns/data/x.md: no facts file sources/claims/x.yaml"],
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
                    f"claims:\n  - id: C1\n    url: https://x/a\n    quote: {quote}\n",
                    encoding="utf-8",
                )
            found = scan(root, lambda url: "<p>Limit is 5.</p>")

        self.assertEqual(
            found,
            {"architecture/patterns/moved.md": ["C1: quote not found on https://x/a"]},
        )

    def test_a_report_names_the_document_and_every_page_for_a_person_to_read(self):
        import tempfile

        from check_claims import write_reports

        found = {"architecture/patterns/moved.md": ["C1: quote not found on https://x/a"]}
        with tempfile.TemporaryDirectory() as folder:
            write_reports(found, Path(folder))
            text = (Path(folder) / "moved.md").read_text(encoding="utf-8")

        self.assertIn("architecture/patterns/moved.md", text)
        self.assertIn("C1: quote not found on https://x/a", text)
        self.assertIn("A person updates the document", text)


if __name__ == "__main__":
    unittest.main()
