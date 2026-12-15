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


def requirement(**fields):
    return {
        "id": "KV-STD-001",
        "topic": "recovery",
        "level": "must",
        "statement": "Turn on purge protection.",
        "rationale": "A deleted vault could be purged before anyone restores it.",
        "verify": "`enablePurgeProtection` is `true`.",
        "basis": "microsoft-recommends",
        "source": "https://learn.microsoft.com/a",
        "waf": ["RE:09"],
        **fields,
    }


TOPICS = "network identity encryption resilience recovery monitoring threat lifecycle change cost".split()


def version_two(*rows, **fields):
    rows = rows or (requirement(),)
    used = {row.get("topic") for row in rows}
    return {
        "version": 2,
        "resource": "Key Vault",
        "sources_checked": "2026-12-08",
        "review_by": "2027-06-08",
        "not_applicable": {topic: "Nothing to set." for topic in TOPICS if topic not in used},
        "requirements": list(rows),
        **fields,
    }


class VersionTwoTests(unittest.TestCase):
    def test_the_schema_accepts_version_two_and_needs_a_source_for_a_microsoft_basis(self):
        from repo_docs import schema_errors

        def found(data):
            return schema_errors(data, "resource-standard.schema.json", "s")

        block = microsoft()
        del block["sources_checked"], block["review_by"]
        self.assertEqual(found(version_two(microsoft=block)), [])
        row = requirement()
        del row["source"]
        self.assertEqual(found(version_two(row)), ["s: requirements/0: 'source' is a required property"])
        self.assertEqual(found(version_two({**row, "basis": "our-choice"})), [])
        row = requirement()
        del row["rationale"], row["verify"]
        self.assertEqual(len(found(version_two(row))), 2)
        self.assertTrue(found(version_two(requirement(level="could"))))
        self.assertTrue(found(version_two(requirement(set_by=None))))

    def test_a_topic_needs_a_requirement_or_a_reason_but_not_both(self):
        from check_resource_standards import topic_errors

        self.assertEqual(topic_errors(version_two()), [])
        bare = version_two()
        del bare["not_applicable"]["cost"]
        self.assertEqual(
            topic_errors(bare), ["Key Vault: topic cost needs a requirement or a not_applicable reason"]
        )
        both = version_two()
        both["not_applicable"]["recovery"] = "No."
        self.assertEqual(
            topic_errors(both), ["Key Vault: topic recovery has requirements and a not_applicable reason"]
        )

    def test_every_topic_ids_and_links_are_checked(self):
        from check_resource_standards import errors

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "real.txt").write_text("x")
            good = version_two(microsoft=microsoft(requirements=["KV-STD-001", "KV-REQ-001"]))
            good["requirements"][0]["replaces"] = ["KV-REQ-001"]
            self.assertEqual(errors([good], RESOURCES, root), [])
            bare = version_two()
            del bare["not_applicable"]["cost"]
            self.assertEqual(
                errors([bare], RESOURCES, root),
                ["Key Vault: topic cost needs a requirement or a not_applicable reason"],
            )
            both = version_two()
            both["not_applicable"]["recovery"] = "No."
            self.assertEqual(
                errors([both], RESOURCES, root),
                ["Key Vault: topic recovery has requirements and a not_applicable reason"],
            )
            bad = version_two(
                requirement(set_by="infra/gone", checked_by="GR-009", waf=["SE:13"], proven_by=["gone.md"]),
                requirement(),
            )
            self.assertEqual(
                sorted(errors([bad], RESOURCES, root)),
                [
                    "KV-STD-001: id used more than once",
                    "KV-STD-001: missing infra/gone",
                    "KV-STD-001: no guardrail GR-009",
                    "KV-STD-001: no such Well-Architected code SE:13",
                    "KV-STD-001: proof not found: gone.md",
                ],
            )

    def test_a_statement_is_one_sentence_with_one_outcome_that_starts_with_a_verb(self):
        from check_resource_standards import errors

        def found(statement):
            return errors([version_two(requirement(statement=statement))], RESOURCES, Path("."))

        self.assertEqual(found("Set retention to [your: log retention days]."), [])
        for statement, problem in [
            ("The vault is private.", "start with a verb from VERBS"),
            ("Turn on purge protection. Keep it on.", "write one sentence ending in a full stop"),
            ("Turn on purge protection", "write one sentence ending in a full stop"),
            ("Turn on purge protection and disable public access.", "one outcome; split at 'and disable'"),
            ("Use our vault.", "do not write 'our'"),
            ("Use the repository vault.", "do not write 'repository'"),
            ("Use Microsoft keys.", "do not write 'Microsoft'"),
        ]:
            self.assertEqual(found(statement), [f"KV-STD-001: {problem}"], statement)

    def test_the_index_counts_musts_and_shoulds(self):
        from check_resource_standards import index

        data = version_two(requirement(), requirement(id="KV-STD-002", level="should"))
        page = index({"key-vault": data}, RESOURCES)
        self.assertIn("| Key Vault | [1 must, 1 should](key-vault.md) |", page)

    def test_a_line_cited_by_its_old_id_is_not_listed_as_outside_the_guide(self):
        from check_resource_standards import pages

        data = version_two(
            requirement(replaces=["KV-REQ-001"]),
            requirement(id="KV-STD-002"),
            microsoft=microsoft(requirements=["KV-REQ-001"]),
        )
        page = pages({"key-vault": data}, RESOURCES)["key-vault.md"]
        own = page.split("### Requirements not taken from this guide")[1]
        self.assertIn("\nKV-STD-002.\n", own)

    def test_the_index_says_a_should_line_needs_only_a_recorded_reason(self):
        from check_resource_standards import index

        note = "a **Should** line needs only a recorded reason"
        self.assertIn(note, index({"key-vault": version_two()}, RESOURCES))
        self.assertNotIn(note, index({"key-vault": standard()}, RESOURCES))

    def test_the_page_has_one_table_per_topic_then_the_evidence(self):
        from check_resource_standards import render

        should = requirement(
            id="KV-REQ-001", topic="cost", level="should", basis="our-choice", waf=[],
            statement="Review spend.", when="In production.", gap="No budget.",
            proven_by=["scripts/t.py"], checked_by="GR-003", replaces=["KV-REQ-009"],
        )
        del should["source"]
        data = version_two(requirement(), should, microsoft=microsoft())
        data["not_applicable"]["threat"] = "No plan exists."
        page = render(data, {"KV-STD-001", "KV-REQ-001"})
        self.assertTrue(page.startswith("---\ntype: resource-standard\n"))
        self.assertIn("sources_checked: 2026-12-08\nreview_by: 2027-06-08\n", page)
        self.assertIn("MoSCoW Must or Should", page)
        self.assertIn("repository's judgement", page)
        self.assertIn("**Basis**", page)
        self.assertIn(
            "## Recovery\n\n"
            "| ID | Level | Requirement | Rationale | How to verify | Exception | Basis |\n"
            "| --- | --- | --- | --- | --- | --- | --- |\n"
            "| KV-STD-001 | Must | Turn on purge protection. | A deleted vault could be purged "
            "before anyone restores it. | `enablePurgeProtection` is `true`. | Approved exception only "
            "| [Microsoft recommends](https://learn.microsoft.com/a) |\n",
            page,
        )
        self.assertIn(
            "| KV-REQ-001 (was KV-REQ-009) | Should | Review spend.<br>Applies when: In production. "
            "| A deleted vault",
            page,
        )
        self.assertIn("| Record why | Our choice |", page)
        self.assertIn("## Threat protection\n\nNot applicable: No plan exists.\n", page)
        evidence = page.split("## Evidence and gaps")[1].split("## Well-Architected")[0]
        self.assertIn("| ID | Set by | Checked by | Test or runbook | Gap | WAF |", evidence)
        self.assertIn(
            "| KV-REQ-001 | You set it | GR-003 | [t.py](../../scripts/t.py) | No budget. | None fits |",
            evidence,
        )
        self.assertIn("| KV-STD-001 | You set it | Not checked | None | | [RE:09](", evidence)
        self.assertLess(page.index("## Network"), page.index("## Recovery"))
        self.assertIn("## Well-Architected coverage", page)
        self.assertIn("## Also advised by Microsoft", page)


def default(**fields):
    return {
        "value": True,
        "input": "purge_protection_enabled",
        "source": "https://learn.microsoft.com/a",
        **fields,
    }


class DefaultTests(unittest.TestCase):
    def test_the_page_shows_each_default_and_what_a_line_aligns_with(self):
        from check_resource_standards import render

        data = version_two(
            requirement(default=default(), aligns=["NIST SP 800-53 Rev. 5 CP-9", "APRA CPS 234 para 15"]),
            requirement(
                id="KV-STD-002",
                default=default(value=["a", "b"], unit="days", input="x", source="our-choice", note="Why."),
            ),
            requirement(id="KV-STD-003"),
        )
        page = render(data)
        self.assertIn("| How to verify | Default | Exception |", page)
        self.assertIn(
            "| `true`<br>Input `purge_protection_enabled`<br>[Microsoft](https://learn.microsoft.com/a) |",
            page,
        )
        self.assertIn("| `a`, `b` days<br>Input `x`<br>Our choice: Why. |", page)
        self.assertIn("| None | Approved exception only |", page)
        self.assertIn("| Gap | WAF | Aligns with |", page)
        self.assertIn("| NIST SP 800-53 Rev. 5 CP-9, APRA CPS 234 para 15 |", page)
        self.assertIn("not an assessment or evidence of compliance", page)
        self.assertIn("only to organisations APRA regulates", page)
        self.assertIn("No Terraform here reads these defaults yet", page)
        empty = render(version_two(requirement(default=default(value=[]))))
        self.assertIn("| Empty list<br>Input", empty)
        plain = render(version_two())
        self.assertNotIn("| Default |", plain)
        self.assertNotIn("Aligns with", plain)


    def test_the_schema_limits_default_sources_and_alignment_identifiers(self):
        from repo_docs import schema_errors

        def found(**fields):
            return schema_errors(version_two(requirement(**fields)), "resource-standard.schema.json", "s")

        for source in (
            "https://learn.microsoft.com/a",
            "https://pages.nist.gov/800-63-4/",
            "https://handbook.apra.gov.au/standard/cps-234",
        ):
            self.assertEqual(found(default=default(source=source)), [], source)
        self.assertEqual(found(default=default(source="our-choice", note="Why.")), [])
        self.assertTrue(found(default=default(source="our-choice")))
        self.assertTrue(found(default=default(source="https://example.com/a")))
        self.assertTrue(found(default=default(source="https://nist.gov.example.com/a")))
        self.assertTrue(found(default=default(input="NotSnake")))
        self.assertTrue(found(default=default(value="[your: days]")))
        self.assertTrue(found(default=default(value={"a": 1})))
        for good in ("MCSB v1.0 PA-4", "NIST SP 800-53 Rev. 5 AC-2(1)", "CIS Azure Foundations 3.0.0 9.1",
                     "APRA CPS 230 para 34"):
            self.assertEqual(found(aligns=[good]), [], good)
        self.assertTrue(found(aligns=["ISO 27001 A.5"]))
        self.assertTrue(found(aligns=["AC-2"]))


    def test_an_input_name_is_used_once_and_a_default_source_has_a_claim(self):
        from check_resource_standards import claim_errors, errors

        data = version_two(requirement(default=default()), requirement(id="KV-STD-002", default=default()))
        self.assertEqual(
            errors([data], RESOURCES, Path(".")),
            ["KV-STD-002: input purge_protection_enabled used more than once"],
        )
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            one = version_two(requirement(default=default()))
            missing = ["KV-STD-001: default source has no claim in sources/claims/key-vault.yaml"]
            self.assertEqual(claim_errors("key-vault", one, root), missing)
            (root / "sources/claims").mkdir(parents=True)
            claims = root / "sources/claims/key-vault.yaml"
            claims.write_text("claims:\n- url: https://learn.microsoft.com/b\n")
            self.assertEqual(claim_errors("key-vault", one, root), missing)
            claims.write_text("claims:\n- url: https://learn.microsoft.com/a\n")
            self.assertEqual(claim_errors("key-vault", one, root), [])
            ours = version_two(requirement(default=default(source="our-choice", note="Why.")))
            self.assertEqual(claim_errors("none", ours, root), [])


class ResourceStandardTests(unittest.TestCase):
    def test_index_counts_additional_obligations_but_not_aliases_or_advice(self):
        from check_resource_standards import index

        data = standard(replaces=["KV-REQ-005"])
        data["also_required"] = [{"id": "KV-REQ-007"}]
        data["microsoft"] = microsoft()
        self.assertIn("[2 musts](vault.md)", index({"vault": data}, RESOURCES))

    def test_adoption_stops_are_visible_before_the_first_table(self):
        from check_resource_standards import render
        from repo_docs import ROOT, load_yaml

        for slug, identifier, limit in [
            ("data-lake-storage", "ADLS-STD-009", "BLOB-STD-010"),
            ("container-instances", "ACI-STD-006", "GR-001"),
            ("hub-spoke-platform", "HUB-STD-020", "UDP"),
            ("log-analytics", "LAW-STD-019", "historical"),
        ]:
            data = load_yaml(ROOT / "architecture/standards" / (slug + ".yaml"))
            intro = render(data).split("## ", 1)[0]
            self.assertIn(identifier, intro)
            self.assertIn(limit, intro)
            self.assertIn("**Stop", intro)

    def test_blocked_profiles_match_the_implemented_dependencies(self):
        from repo_docs import ROOT, load_yaml

        def row(slug, identifier):
            data = load_yaml(ROOT / "architecture/standards" / (slug + ".yaml"))
            rows = data["requirements"] if data["version"] == 2 else data["musts"]
            return next(r for r in rows if r["id"] == identifier)

        blob = row("blob-storage", "BLOB-STD-010")
        self.assertIn("versioning", blob["statement"])
        self.assertNotIn("unless", blob)
        self.assertNotIn("exception", blob)
        lake = row("data-lake-storage", "ADLS-STD-009")
        self.assertIn("permissions", lake["adoption_stop"])
        self.assertIn("recovery", lake["verify"])
        pull = row("container-instances", "ACI-STD-006")
        self.assertIn("fresh digest pull", pull["adoption_stop"])
        self.assertIn("unauthorised", pull["adoption_stop"])
        modules = ROOT / "infra/terraform/modules"
        storage = (modules / "data/data-lake-storage/main.tf").read_text(encoding="utf-8")
        registry = (modules / "containers/container-registry/main.tf").read_text(encoding="utf-8")
        self.assertRegex(storage, r"(?m)^ +is_hns_enabled\s*= true$")
        self.assertRegex(storage, r"(?m)^ +versioning_enabled\s*= false$")
        self.assertRegex(registry, r'(?m)^ +network_rule_bypass_option\s*= "None"$')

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

    def test_the_template_is_version_two_and_passes_its_own_checks(self):
        from check_resource_standards import errors
        from repo_docs import ROOT, load_yaml

        template = load_yaml(ROOT / "template/resource-standard-template.yaml")
        found = errors([template], [{"name": template["resource"]}], ROOT)
        self.assertEqual((template["version"], found), (2, []))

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

    def test_v1_identifies_paired_requirement_checks_without_a_global_guardrail(self):
        from check_resource_standards import render

        checkov = "infra/policy-as-code/checkov/acr/ACR_STD_004.py"
        opa = "infra/policy-as-code/opa/acr/ACR_STD_004.rego"

        def page(proofs, guardrail=None):
            return render(standard("Container Registry", id="ACR-STD-004", checked_by=guardrail,
                                   must="Keep the admin account disabled.", proven_by=proofs))

        self.assertIn("| Checkov and OPA (plan) |", page([checkov, opa]))
        self.assertIn("| GR-001 |", page([checkov, opa], "GR-001"))
        for wrong in (opa.replace("004", "005"), opa.replace("acr/", "other/"),
                      opa.replace(".rego", "_test.rego")):
            self.assertNotIn("| Checkov and OPA (plan) |", page([checkov, wrong]))

    def test_acr_identity_requirements_have_their_own_plan_checks(self):
        from check_resource_standards import ROOT, load_yaml, render

        data = load_yaml(ROOT / "architecture/standards/container-registry.yaml")
        rows = {row["id"]: row for row in data.get("requirements", data.get("musts", []))}
        self.assertEqual(rows["ACR-STD-003"]["checked_by"], "GR-001")
        for key in ("ACR-STD-004", "ACR-STD-005"):
            self.assertIsNone(rows[key].get("checked_by"))
            line = next(s for s in render(data).splitlines() if s.startswith(f"| {key} "))
            self.assertNotIn("GR-002", line)
            if data.get("version") == 2:
                # The version 2 page has no Checked by label for plan checks yet,
                # so check the proof files the row names instead.
                proofs = " ".join(rows[key]["proven_by"])
                stem = key.replace("-", "_")
                for part in (f"checkov/acr/{stem}.py", f"opa/acr/{stem}.rego", f"opa/acr/{stem}_test.rego"):
                    self.assertIn(part, proofs)
            else:
                self.assertIn("| Checkov and OPA (plan) |", line)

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
