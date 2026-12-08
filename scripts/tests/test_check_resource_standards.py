import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

RESOURCES = [{"name": "Key Vault"}]


def standard(resource="Key Vault", **must):
    return {
        "resource": resource,
        "musts": [
            {
                "id": "KV-STD-001",
                "must": "Turn on purge protection.",
                "source": "https://learn.microsoft.com/a",
                "set_by": None,
                "checked_by": None,
                **must,
            }
        ],
    }


def microsoft(**row):
    base = {
        "id": "KV-MS-001",
        "pillar": "security",
        "section": "checklist",
        "summary": "Filter traffic.",
        "answer": "in-code",
        "evidence": ["real.txt"],
    }
    return {
        "source_url": "https://learn.microsoft.com/azure/x",
        "sources_checked": "2026-12-08",
        "review_by": "2027-06-08",
        "recommendations": [{**base, **row}],
    }


class ResourceStandardTests(unittest.TestCase):
    def test_microsoft_advice_follows_the_musts(self):
        from check_resource_standards import render

        page = render({**standard(), "microsoft": microsoft()})
        advice = page.split("## Also advised by Microsoft")[1]
        self.assertIn("1 recommendations: 1 in code, 0 for you to do, 0 not covered.", advice)
        self.assertIn("### Security", advice)
        self.assertIn("| KV-MS-001 | Filter traffic. | In code | [real.txt](../../real.txt) |", advice)
        self.assertLess(page.index("| KV-STD-001 |"), page.index("## Also advised"))
        self.assertNotIn("## Also advised", render(standard()))

    def test_a_page_with_microsoft_advice_says_where_it_came_from_and_when(self):
        from check_resource_standards import render

        block = microsoft(summary="a | b", requirements=["KV-REQ-001"])
        block["service_guide"] = False
        block["other_sources"] = ["https://learn.microsoft.com/azure/y"]
        page = render({**standard(), "microsoft": block}, {"KV-REQ-001", "KV-REQ-002"})
        self.assertTrue(page.startswith(
            "---\ntype: resource-standard\nmaturity: guidance\n"
            "sources_checked: 2026-12-08\nreview_by: 2027-06-08\n---\n\n# Key Vault standard\n"
        ))
        self.assertIn("[Microsoft guidance](https://learn.microsoft.com/azure/x)", page)
        self.assertIn("no Well-Architected service guide", page)
        self.assertIn("<https://learn.microsoft.com/azure/y>", page)
        self.assertIn(r"a \| b", page)
        own = page.split("### Requirements not taken from this guide")[1]
        self.assertIn("KV-REQ-002", own)
        self.assertNotIn("KV-REQ-001", own)
        self.assertNotIn("Requirements not taken", render({**standard(), "microsoft": block}))
        self.assertTrue(render(standard()).startswith("# Key Vault standard"))

    def test_microsoft_rows_must_be_backed(self):
        from check_resource_standards import errors

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "real.txt").write_text("x")

            def found(block):
                data = {**standard(replaces=["KV-REQ-001"]), "microsoft": block}
                return errors([data], RESOURCES, root)

            self.assertEqual(found(microsoft(requirements=["KV-REQ-001"])), [])
            self.assertEqual(
                found(microsoft(evidence=["gone.txt"])),
                ["KV-MS-001: evidence not found: gone.txt"],
            )
            self.assertEqual(found(microsoft(evidence=[])), ["KV-MS-001: in-code needs evidence"])
            self.assertEqual(
                found(microsoft(answer="not-covered", evidence=[])),
                ["KV-MS-001: not-covered needs a note"],
            )
            self.assertEqual(
                found(microsoft(requirements=["KV-REQ-999"])),
                ["KV-MS-001: unknown requirement KV-REQ-999"],
            )
            twice = microsoft()
            twice["recommendations"] *= 2
            self.assertEqual(found(twice), ["KV-MS-001: repeated id"])

    def test_the_template_validates_against_the_schema(self):
        from repo_docs import ROOT, load_yaml, schema_errors

        template = load_yaml(ROOT / "template/resource-standard-template.yaml")
        self.assertIn("microsoft", template)
        self.assertEqual(schema_errors(template, "resource-standard.schema.json", "template"), [])

    def test_standard_pages_with_front_matter_are_checked_like_other_documents(self):
        from repo_docs import ROOT, front_matter
        from validate_docs import documents

        found = {p.relative_to(ROOT).as_posix(): kind for p, kind in documents()}
        pages = {
            p.relative_to(ROOT).as_posix()
            for p in (ROOT / "architecture/standards").glob("*.md")
            if front_matter(p)
        }
        self.assertTrue(pages)
        self.assertEqual({p for p, kind in found.items() if kind == "resource-standard"}, pages)
        self.assertNotIn("recommendations", found.values())

    def test_the_index_shows_which_resources_have_a_standard(self):
        from check_resource_standards import index

        page = index({"key-vault": standard()}, [*RESOURCES, {"name": "Event Hubs"}])
        self.assertIn("**1 of 2 resources have a standard.**", page)
        self.assertIn("[GR-003](all-resources/GR-003-mandatory-finops-tags.md)", page)
        self.assertIn("| Key Vault | [1 must](key-vault.md) |", page)
        self.assertIn("| Event Hubs | Not written |", page)
        self.assertIn("cannot find a recommendation that was never copied", page)

    def test_the_page_says_what_you_must_do_and_what_checks_it(self):
        from check_resource_standards import render

        page = render(
            standard(
                set_by="infra/terraform/modules/security/key-vault",
                checked_by="GR-001",
                unless="A throwaway test vault.",
            )
        )
        self.assertIn("# Key Vault standard", page)
        self.assertIn("If you provision Key Vault, it must meet every line below.", page)
        self.assertIn(
            "| KV-STD-001 | Turn on purge protection. | A throwaway test vault. "
            "| [key-vault](../../infra/terraform/modules/security/key-vault) | GR-001 "
            "| [Microsoft](https://learn.microsoft.com/a) |",
            page,
        )
        bare = render(standard())
        self.assertIn("| KV-STD-001 | Turn on purge protection. | No exception "
                      "| You set it | Not checked |", bare)

    def test_a_must_shows_what_proves_it(self):
        from check_resource_standards import render

        page = render(standard(proven_by=["architecture/runbooks/key-vault.md", "scripts/t.py"]))
        self.assertIn("| ID | You must | Unless | Set by | Checked by | Test or runbook | Source |", page)
        self.assertIn(
            "| [key-vault.md](../../architecture/runbooks/key-vault.md), "
            "[t.py](../../scripts/t.py) |",
            page,
        )
        self.assertNotIn("Test or runbook", render(standard()))

    def test_proof_paths_must_exist(self):
        from check_resource_standards import errors

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "t.py").write_text("x")
            self.assertEqual(errors([standard(proven_by=["t.py"])], RESOURCES, root), [])
            self.assertEqual(
                errors([standard(proven_by=["gone.md"])], RESOURCES, root),
                ["KV-STD-001: proof not found: gone.md"],
            )

    def test_the_schema_needs_well_architected_codes_on_every_line(self):
        from repo_docs import schema_errors

        def found(must, also):
            data = {
                "version": 1,
                **standard(**must),
                "also_required": [{"id": "KV-REQ-002", "statement": "It must.", **also}],
            }
            return sorted(e.split(": ", 1)[1] for e in schema_errors(data, "resource-standard.schema.json", "s"))

        self.assertEqual(found({"waf": []}, {"waf": ["SE:06"]}), [])
        self.assertEqual(
            found({}, {}),
            ["also_required/0: 'waf' is a required property",
             "musts/0: 'waf' is a required property"],
        )
        self.assertTrue(found({"waf": ["XX:01"]}, {"waf": []}))

    def test_the_schema_accepts_proof_replaced_ids_and_other_requirements(self):
        from repo_docs import schema_errors

        data = {
            "version": 1,
            **standard(proven_by=["scripts/t.py"], replaces=["KV-REQ-001"], waf=["SE:06"]),
            "also_required": [
                {"id": "KV-REQ-002", "statement": "Recovery must be rehearsed.", "waf": [],
                 "proven_by": ["architecture/runbooks/key-vault.md"], "gap": "No exercise."}
            ],
        }
        self.assertEqual(schema_errors(data, "resource-standard.schema.json", "s"), [])

    def test_other_requirements_sit_between_the_musts_and_the_advice(self):
        from check_resource_standards import render

        also = [
            {"id": "KV-REQ-002", "statement": "Recovery must be rehearsed.",
             "proven_by": ["architecture/runbooks/key-vault.md"], "gap": "No exercise."},
            {"id": "KV-REQ-003", "statement": "Roles must be narrow."},
        ]
        page = render({**standard(), "also_required": also, "microsoft": microsoft()})
        section = page.split("## Also required")[1].split("## Also advised")[0]
        self.assertIn(
            "| KV-REQ-002 | Recovery must be rehearsed. "
            "| [key-vault.md](../../architecture/runbooks/key-vault.md) | No exercise. |",
            section,
        )
        self.assertIn("| KV-REQ-003 | Roles must be narrow. | None | |", section)
        self.assertLess(page.index("| KV-STD-001 |"), page.index("## Also required"))
        self.assertNotIn("## Also required", render(standard()))

    def test_microsoft_rows_may_cite_ids_kept_in_the_standard(self):
        from check_resource_standards import errors, pages

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "real.txt").write_text("x")
            block = microsoft(requirements=["KV-REQ-001", "KV-REQ-002"])
            data = {
                **standard(replaces=["KV-REQ-001"]),
                "also_required": [
                    {"id": "KV-REQ-002", "statement": "It must a."},
                    {"id": "KV-REQ-003", "statement": "It must b."},
                ],
                "microsoft": block,
            }
            self.assertEqual(errors([data], RESOURCES, root), [])
            page = pages({"key-vault": data}, RESOURCES)["key-vault.md"]
            self.assertIn("| KV-STD-001 (was KV-REQ-001) |", page)
            own = page.split("### Requirements not taken from this guide")[1]
            self.assertIn("\nKV-REQ-003.\n", own)

    def test_the_requirement_register_field_is_gone(self):
        from repo_docs import schema_errors

        data = {"version": 1, **standard(), "microsoft": microsoft()}
        data["microsoft"]["requirement_register"] = "architecture/requirements/key-vault.yaml"
        self.assertTrue(schema_errors(data, "resource-standard.schema.json", "s"))

    def test_another_requirement_states_one_outcome_under_its_own_id(self):
        from check_resource_standards import errors

        also = [
            {"id": "KV-REQ-001", "statement": "It must log and must alert."},
            {"id": "KV-REQ-002", "statement": "It must log."},
        ]
        data = {**standard(replaces=["KV-REQ-002"]), "also_required": also}
        self.assertEqual(
            errors([data], RESOURCES, Path(".")),
            [
                "KV-REQ-001: joins outcomes; use one 'must' each",
                "KV-REQ-002: id used more than once",
            ],
        )

    def test_each_line_shows_its_well_architected_codes_and_pillar_gaps(self):
        from check_resource_standards import render

        also = [{"id": "KV-REQ-001", "statement": "It must log.", "waf": []}]
        page = render({**standard(waf=["SE:06", "SE:07", "RE:09"]), "also_required": also})
        link = "[SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking)"
        self.assertIn("| Source | WAF |", page)
        self.assertIn(f"| {link}, [SE:07](", page)
        self.assertIn("| Gap | WAF |", page)
        self.assertIn("| KV-REQ-001 | It must log. | None | | None fits |", page)
        coverage = page.split("## Well-Architected coverage")[1]
        self.assertIn("repository judgement, not a Microsoft assessment", coverage)
        self.assertIn("does not mean the advice is met", coverage)
        for row in ("| Reliability | 1 |", "| Security | 1 |", "| Cost Optimization | No line |",
                    "| Operational Excellence | No line |", "| Performance Efficiency | No line |"):
            self.assertIn(row, coverage)

    def test_writing_named_standards_leaves_shared_pages_alone(self):
        from check_resource_standards import writes

        self.assertTrue(writes("README.md", ["--write"]))
        self.assertTrue(writes("aks.md", ["--write", "aks"]))
        self.assertFalse(writes("README.md", ["--write", "aks"]))
        self.assertFalse(writes("key-vault.md", ["--write", "aks"]))
        self.assertFalse(writes("aks.md", []))

    def test_a_code_that_is_not_on_a_checklist_is_an_error(self):
        from check_resource_standards import errors

        self.assertEqual(
            errors([standard(waf=["SE:13", "PE:12"])], RESOURCES, Path(".")),
            ["KV-STD-001: no such Well-Architected code SE:13"],
        )

    def test_names_paths_and_checks_must_be_real(self):
        from check_resource_standards import errors

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "architecture/standards/all-resources").mkdir(parents=True)
            (root / "architecture/standards/all-resources/GR-001-network.md").write_text("x")
            self.assertEqual(errors([standard(checked_by="GR-001")], RESOURCES, root), [])
            bad = standard("Nope", set_by="missing.md", checked_by="GR-009")
            found = errors([bad, bad], RESOURCES, root)
            self.assertEqual(
                found[:3],
                [
                    "Nope: not in resource-coverage.yaml",
                    "KV-STD-001: missing missing.md",
                    "KV-STD-001: no guardrail GR-009",
                ],
            )
            self.assertIn("KV-STD-001: id used more than once", found)
