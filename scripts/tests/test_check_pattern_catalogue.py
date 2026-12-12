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

    def test_separate_examples_need_code_and_documentation_and_have_no_service_root(self):
        from check_pattern_catalogue import terraform_cell

        path = "infra/terraform/examples/one"
        item = entry(component_roots=[path])
        self.assertEqual(len(self.errors(item)), 2)
        self.write(path + "/main.tf", "module")
        self.write(path + "/README.md", "Guide")
        self.assertEqual(self.errors(item), [])
        self.assertEqual(terraform_cell(item), f"[one](../{path}/README.md)")
        self.assertIn("choose a Terraform root", self.errors(dict(item, terraform_root=path))[0])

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
            "| No | [Yes](patterns/data/one.md) | No | guidance |",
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

    def test_an_entry_without_a_pattern_document_must_be_planned(self):
        planned = entry(name="data-two-private", pattern_doc=None, maturity="planned")
        claimed = entry(name="data-three-private", pattern_doc=None)
        self.assertEqual(
            self.errors(entry(), planned, claimed),
            ["data-three-private: maturity is guidance, but there is no pattern document"],
        )

    def test_the_page_groups_by_domain_and_links_the_reference_architecture(self):
        from check_pattern_catalogue import render

        planned = entry(
            pattern_doc=None,
            maturity="planned",
            reference_architecture="architecture/reference-architectures/data/one.md",
            context="c",
            problem="p",
            apply_when="a",
            do_not_apply_when="d",
            you_supply=[],
            notes="n",
            sources=["https://learn.microsoft.com/azure/x"],
        )
        page = render({"patterns": [planned]})
        self.assertIn("## Data", page)
        self.assertIn(
            "| A store | [`data-one-private`](#data-one-private) "
            "| [Yes](reference-architectures/data/one.md) | No | No | planned |",
            page,
        )
        self.assertIn("**You supply:** Not defined yet", page)

    def test_an_entry_takes_the_decisions_of_its_resource(self):
        from check_pattern_catalogue import decisions

        resources = [
            {"architecture": "a.md", "adrs": ["architecture/standards/decisions/0002-b.md"]},
            {"patterns": [DOC], "adrs": ["architecture/standards/decisions/0001-a.md"]},
            {"architecture": "other.md", "adrs": ["architecture/standards/decisions/0009-z.md"]},
        ]
        self.assertEqual(
            decisions(entry(reference_architecture="a.md"), resources),
            ["architecture/standards/decisions/0001-a.md", "architecture/standards/decisions/0002-b.md"],
        )

    def test_every_resource_in_the_coverage_register_has_an_entry(self):
        self.write(
            "architecture/resource-coverage.yaml",
            "resources:\n  - name: Blob\n    architecture: ra/blob.md\n",
        )
        self.assertEqual(self.errors(entry()), ["Blob: not in the catalogue"])

    def test_the_next_batch_is_the_first_planned_entries_as_document_paths(self):
        from check_pattern_catalogue import next_batch

        planned = [
            entry(name=f"data-store{n}-standard", pattern_doc=None, maturity="planned")
            for n in range(6)
        ]
        self.assertEqual(
            next_batch({"patterns": [entry(), *planned]}),
            [f"architecture/patterns/data/store{n}-standard.md" for n in range(4)],
        )


if __name__ == "__main__":
    unittest.main()
