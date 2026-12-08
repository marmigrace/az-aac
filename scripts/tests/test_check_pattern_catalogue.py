import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

DOC = "architecture/patterns/data/one.md"


def entry(**changes):
    return {
        "name": "data-one-private",
        "need": "A store",
        "pattern_doc": DOC,
        "terraform_root": None,
        "maturity": "guidance",
        "needs": [],
        **changes,
    }


class CatalogueTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.write(DOC, "---\nmaturity: guidance\n---\n")

    def write(self, path, text):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text, encoding="utf-8")

    def errors(self, *entries):
        from check_pattern_catalogue import errors

        return errors({"patterns": list(entries)}, self.root)

    def test_a_pattern_document_must_be_in_the_catalogue(self):
        self.write("architecture/patterns/data/two.md", "---\nmaturity: guidance\n---\n")
        self.assertEqual(
            self.errors(entry()),
            ["architecture/patterns/data/two.md: not in the catalogue"],
        )

    def test_maturity_must_match_the_pattern_document(self):
        self.assertEqual(
            self.errors(entry(maturity="buildable")),
            ["data-one-private: maturity is buildable, but the pattern says guidance"],
        )

    def test_paths_names_and_needs_must_be_real(self):
        broken = entry(terraform_root="infra/terraform/examples/gone", needs=["data-two-private"])
        self.assertEqual(
            self.errors(broken, entry()),
            [
                "data-one-private: missing infra/terraform/examples/gone",
                "data-one-private: needs unknown entry data-two-private",
                "data-one-private: listed more than once",
            ],
        )

    def test_the_page_lists_each_entry_with_its_status_and_guidance(self):
        from check_pattern_catalogue import render

        page = render(
            {
                "patterns": [
                    entry(
                        context="Behind the app.",
                        problem="Stores things.",
                        apply_when="You store things.",
                        do_not_apply_when="You do not.",
                        you_supply=["Subnet"],
                        notes="Costs money.",
                        sources=["https://learn.microsoft.com/azure/x"],
                    )
                ]
            }
        )
        self.assertIn(
            "| A store | [`data-one-private`](#data-one-private) "
            "| [Yes](patterns/data/one.md) | No | guidance |",
            page,
        )
        for text in (
            "### data-one-private",
            "**When to apply:** You store things.",
            "**When not to apply:** You do not.",
            "**You supply:** Subnet",
            "<https://learn.microsoft.com/azure/x>",
        ):
            self.assertIn(text, page)


if __name__ == "__main__":
    unittest.main()
