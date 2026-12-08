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


if __name__ == "__main__":
    unittest.main()
