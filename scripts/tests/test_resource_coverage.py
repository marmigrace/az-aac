import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

RA = "architecture/reference-architectures/data/a.md"
PATTERN = "architecture/patterns/data/p.md"
MODULE = "infra/terraform/modules/data/m"


def repo(tmp_path, outline=False):
    for path, text in {
        RA: "---\noutline: true\n---\n" if outline else "---\ntype: ra\n---\n",
        PATTERN: "x",
        f"{MODULE}/main.tf": "x",
    }.items():
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text(text)
    return tmp_path


def register(**row):
    base = {"name": "Example", "domain": "Data", "architecture": RA, "patterns": [PATTERN], "module": MODULE}
    return {"resources": [{**base, **row}], "supporting": []}


def test_every_file_listed_once_passes(tmp_path):
    from check_resource_coverage import errors

    assert errors(register(), repo(tmp_path)) == []


def test_unlisted_files_and_missing_paths_fail(tmp_path):
    from check_resource_coverage import errors

    data = register(patterns=[], module=None, runbook="architecture/runbooks/none.md")
    found = errors(data, repo(tmp_path))
    assert f"{PATTERN}: not in the register" in found
    assert f"{MODULE}: not in the register" in found
    assert "Example: missing architecture/runbooks/none.md" in found


def test_duplicate_architecture_fails(tmp_path):
    from check_resource_coverage import errors

    data = register()
    data["resources"].append({"name": "Again", "domain": "Data", "architecture": RA})
    assert f"{RA}: listed more than once" in errors(data, repo(tmp_path))


def test_render_marks_outline_patterns_and_policy(tmp_path):
    from check_resource_coverage import render

    coverage = {"services": {"data/m": {"GR-001": {"status": "partial"}}}}
    table = render(register(), coverage, repo(tmp_path, outline=True))
    assert "| Example | ○ | 1 | ✓ | – | partial | – | – | – | – | – |" in table


def test_render_policy_dash_when_all_none(tmp_path):
    from check_resource_coverage import render

    coverage = {"services": {"data/m": {"GR-001": {"status": "none"}}}}
    assert "| Example | ✓ | 1 | ✓ | – | – | – | – | – | – | – |" in render(register(), coverage, repo(tmp_path))


def test_render_shows_root_adrs_date_and_azure_test(tmp_path):
    from check_resource_coverage import render

    root = repo(tmp_path)
    (root / RA).write_text("---\nsources_checked: 2026-12-08\n---\n")
    (root / PATTERN).write_text("---\nmaturity: verified\n---\n")
    (root / "infra/terraform/examples/m").mkdir(parents=True)
    data = register(adrs=["one.md", "two.md"])
    table = render(data, {"services": {}}, root)
    assert "| Example | ✓ | 1 | ✓ | ✓ | – | – | 2 | – | 2026-12-08 | – |" in table


def test_tested_in_azure_reads_the_register_proof_not_the_pattern_maturity(tmp_path):
    from check_resource_coverage import render

    root = repo(tmp_path)
    proof = {"date": "2026-12-09", "result": "PASS", "evidence": "evidence/e.md"}
    table = render(register(azure_proof=proof), {"services": {}}, root)
    assert "| Example | ✓ | 1 | ✓ | – | – | – | – | – | – | 2026-12-09 |" in table
    assert "1 tested in Azure." in table


def test_the_real_register_is_valid_and_holds_the_30_programme_topics():
    from check_resource_coverage import REGISTER, schema_problems
    from repo_docs import ROOT, load_yaml

    data = load_yaml(ROOT / REGISTER)
    assert schema_problems(data) == []
    topics = [r for r in data["resources"] if r["programme"]]
    assert len(topics) == 30
    priorities = [r["priority"] for r in topics if r["priority"]]
    assert len(priorities) == len(set(priorities))
    assert all(r["azure_proof"] is None or r["deployable"] for r in data["resources"])


def test_programme_section_lists_topics_in_priority_order_with_status(tmp_path):
    from check_resource_coverage import render

    root = repo(tmp_path)
    data = register(name="Second", programme=True, priority=2, deployable=True)
    data["resources"] += [
        {"name": "Later", "domain": "Data", "programme": True, "priority": None, "deployable": False},
        {"name": "First", "domain": "Data", "programme": True, "priority": 1, "deployable": True,
         "architecture": RA, "azure_proof": {"date": "2026-12-09", "result": "PASS", "evidence": "e"}},
        {"name": "Outside", "domain": "Data", "programme": False},
    ]
    table = render(data, {"services": {}}, root)
    section = table.split("## Programme")[1].split("\n## ")[0]
    assert "3 topics" in section
    assert section.index("| 1 | First |") < section.index("| 2 | Second |") < section.index("| – | Later |")
    assert "| 1 | First | Data | yes | tested in Azure 2026-12-09 |" in section
    assert "| 2 | Second | Data | yes | built, not tested in Azure |" in section
    assert "| – | Later | Data | no | no reference architecture |" in section
    assert "Outside" not in section


def test_a_resource_standard_is_listed_checked_and_shown(tmp_path):
    from check_resource_coverage import HEADINGS, errors, render

    root = repo(tmp_path)
    (root / "architecture/standards").mkdir(parents=True)
    (root / "architecture/standards/m.yaml").write_text("x")
    assert "architecture/standards/m.yaml: not in the register" in errors(register(), root)
    data = register(standard="architecture/standards/m.yaml")
    assert errors(data, root) == []
    assert "Standard" in HEADINGS
    assert not {"Recommendations", "Requirements", "Service guide"} & set(HEADINGS)
    table = render(data, {"services": {}}, root)
    assert "| Example | ✓ | 1 | ✓ | – | – | ✓ | – | – | – | – |" in table
    assert "1 resource standards, 0 runbooks, 0 tested in Azure." in table


def test_resource_without_architecture_is_a_visible_gap(tmp_path):
    from check_resource_coverage import errors, render

    data = register()
    data["resources"].append({"name": "Gap", "domain": "Data"})
    root = repo(tmp_path)
    assert errors(data, root) == []
    assert "| Gap | – | – | – | – | – | – | – | – | – | – |" in render(data, {"services": {}}, root)


def row(**fields):
    base = {
        "name": "Example", "domain": "Data", "deployable": True, "test_group": "ex",
        "kit": None, "programme": False, "priority": None, "azure_proof": None,
    }
    return {"resources": [{**base, **fields}]}


def test_schema_accepts_a_complete_row_and_rejects_a_missing_field():
    from check_resource_coverage import schema_problems

    assert schema_problems(row()) == []
    data = row()
    del data["resources"][0]["kit"]
    assert any("kit" in p for p in schema_problems(data))


def test_a_row_that_is_not_deployable_has_no_group_or_kit():
    from check_resource_coverage import schema_problems

    assert schema_problems(row(deployable=False, test_group=None)) == []
    assert schema_problems(row(deployable=False)) != []
    assert schema_problems(row(deployable=False, test_group=None, kit="key-vault")) != []


def test_a_deployable_row_has_a_test_group_and_a_kit_needs_one():
    from check_resource_coverage import schema_problems

    assert schema_problems(row(test_group=None)) != []
    assert schema_problems(row(kit="key-vault")) == []


def test_priority_needs_the_programme():
    from check_resource_coverage import schema_problems

    assert schema_problems(row(priority=3)) != []
    assert schema_problems(row(programme=True, priority=3)) == []


def test_azure_proof_needs_a_date_a_pass_and_evidence():
    from check_resource_coverage import schema_problems

    proof = {"date": "2026-12-09", "result": "PASS", "evidence": "evidence/kv.md"}
    assert schema_problems(row(azure_proof=proof)) == []
    assert schema_problems(row(azure_proof={"date": "2026-12-09"})) != []
    assert schema_problems(row(azure_proof={**proof, "result": "FAIL"})) != []
    assert schema_problems(row(azure_proof={**proof, "date": "last week"})) != []
    assert schema_problems(row(azure_proof={**proof, "extra": 1})) != []


CELLS = [["A", "✓", "2", "✓", "–", "✓", "✓", "–", "✓", "–", "–"], ["B", "–", "–", "–", "–", "–", "–", "–", "–", "–", "–"]]


def readme_with(block):
    return f"intro\n{block}\noutro\n"


def test_readme_counts_current_pass_and_date_is_kept():
    from datetime import date

    from check_resource_coverage import readme_problems, summary_block

    text = readme_with(summary_block(CELLS, "1 January 2026"))
    found, rewritten = readme_problems(text, CELLS, today=date(2026, 12, 10))
    assert found == []
    assert "Counts as of 10 December 2026" in rewritten


def test_readme_counts_out_of_date_fail():
    from check_resource_coverage import readme_problems, summary_block

    text = readme_with(summary_block(CELLS[:1], "1 January 2026"))
    found, _ = readme_problems(text, CELLS)
    assert found == ["README.md: counts table is out of date"]


def test_readme_without_markers_fails():
    from check_resource_coverage import readme_problems

    found, _ = readme_problems("no markers", CELLS)
    assert found and "missing" in found[0]


def test_supporting_module_is_listed_without_claiming_service_implementation(tmp_path):
    from check_resource_coverage import errors, render

    root = repo(tmp_path)
    data = register(programme=True, deployable=True, supporting_module=MODULE)
    del data["resources"][0]["module"]
    (root / "infra/terraform/examples/m").mkdir(parents=True)
    assert not errors(data, root)
    table = render(data, {"services": {}}, root)
    assert "| Example | ✓ | 1 | component | offline | – |" in table
    assert "supporting component only, no service proof" in table
    assert "1 Terraform modules" in table
    data["resources"][0]["supporting_module"] = MODULE + "-missing"
    assert "Example: missing " + MODULE + "-missing" in errors(data, root)


def test_guidance_without_dedicated_module_is_visible_in_programme(tmp_path):
    from check_resource_coverage import status

    assert status({"patterns": [PATTERN]}, None) == "pattern guidance, no dedicated module"


def test_components_count_individually_and_report_only_existing_examples(tmp_path):
    from check_resource_coverage import errors, render, row_cells, summary_values

    root = repo(tmp_path)
    other = MODULE + "-second"
    (root / other).mkdir()
    (root / "infra/terraform/examples/m").mkdir(parents=True)
    data = row(architecture=RA, patterns=[PATTERN], supporting_modules=[MODULE, other])
    coverage = {"services": {"data/m-second": {"GR-001": {"status": "partial"}}}}
    assert not errors(data, root)
    assert "| Example | ✓ | 1 | 2 components | 1 offline | partial |" in render(data, coverage, root)
    assert summary_values([row_cells(data["resources"][0], coverage, root)])[3] == "2"
    data["resources"].append({"name": "Again", "module": other})
    assert f"{other}: listed more than once" in errors(data, root)


def test_components_need_distinct_module_paths_and_one_kind_of_registration():
    from check_resource_coverage import schema_problems

    assert not schema_problems(row(supporting_modules=[MODULE, MODULE + "-other"]))
    for invalid in ([], [MODULE, MODULE], ["elsewhere"]):
        assert schema_problems(row(supporting_modules=invalid))
    assert schema_problems(row(module=MODULE, supporting_modules=[MODULE]))
    assert schema_problems(row(supporting_module=MODULE, supporting_modules=[MODULE]))


def test_gaps_count_each_deployable_resource_once_and_show_the_programme_subset(tmp_path):
    from check_resource_coverage import render

    data = register(programme=True, deployable=True, module=None, supporting_modules=[MODULE, MODULE + "-second"])
    data["resources"] += [
        {"name": "Outside", "domain": "Data", "deployable": True, "programme": False,
         "runbook": "architecture/runbooks/outside.md", "azure_proof": {"date": "2026-12-09"}},
        {"name": "Reference", "domain": "Data", "deployable": False, "programme": True},
    ]
    coverage = {"services": {"data/m": {"GR-001": {"status": "partial"}}}}
    table = render(data, coverage, repo(tmp_path))
    assert "2 Terraform modules across 1 resource" in table
    assert "| All deployable resources | 2 | 1 | 1 | 1 | 1 | 1 |" in table
    assert "| Deployable programme topics | 1 | 0 | 0 | 0 | 1 | 1 |" in table
    assert "| [Data](#data) | 1 | Outside |" in table
    assert "### Patterns without a registered runbook\n\nExample." in table
    assert "### Patterns without a registered module or component" not in table
    del data["resources"][0]["supporting_modules"]
    assert "### Patterns without a registered module or component\n\nExample." in render(data, coverage, tmp_path)


def test_composition_counts_resource_coverage_without_inventing_a_module(tmp_path):
    from check_resource_coverage import errors, render, row_cells, summary_values

    root = repo(tmp_path)
    composition = 'infra/terraform/environments/reference-landing-zone'
    (root / composition).mkdir(parents=True)
    (root / composition / 'main.tf').write_text('module "hub" {}')
    data = row(architecture=RA, patterns=[PATTERN], composition=composition, supporting_module=MODULE)
    del data['resources'][0]['supporting_module']
    # Existing components stay registered against their own service.
    data['supporting'] = [MODULE]
    assert not errors(data, root)
    cells = row_cells(data['resources'][0], {'services': {}}, root)
    assert cells[3:6] == ['composition', '✓', '–']
    assert summary_values([cells])[3] == '0'
    table = render(data, {'services': {}}, root)
    assert '0 Terraform modules and 1 composition(s) across 1 resource' in table
    assert '| All deployable resources | 1 | 0 | 0 | 1 | 1 | 1 |' in table


def test_composition_requires_a_real_root_and_valid_registration(tmp_path):
    from check_resource_coverage import errors, schema_problems

    composition = 'infra/terraform/environments/reference-landing-zone'
    assert not schema_problems(row(composition=composition))
    for key, value in [('module', MODULE), ('supporting_module', MODULE), ('supporting_modules', [MODULE])]:
        assert schema_problems(row(composition=composition, **{key: value}))
    assert schema_problems(row(composition='infra/terraform/modules/data/m'))
    data = row(composition=composition)
    assert any('composition needs main.tf' in issue for issue in errors(data, tmp_path))


def test_composition_does_not_inherit_unrelated_module_policy_credit(tmp_path):
    from check_resource_coverage import row_cells

    root = repo(tmp_path)
    data = row(composition='infra/terraform/environments/reference-landing-zone')
    coverage = {'services': {'data/m': {'GR-001': {'status': 'implemented'}}}}
    assert row_cells(data['resources'][0], coverage, root)[5] == '–'


def test_direct_note_counts_rows_without_a_test_kit(tmp_path):
    from check_resource_coverage import direct_note
    (tmp_path / "infra/tests/azure/kit").mkdir(parents=True)
    (tmp_path / "infra/tests/azure/kit/service.sh").write_text("")
    register = {"resources": [
        {"azure_proof": {"evidence": "infra/tests/azure/kit/e.md"}},
        {"azure_proof": {"evidence": "infra/tests/azure/direct/e.md"}},
        {"azure_proof": None},
    ]}
    note = direct_note(register, tmp_path)
    assert note[0].startswith("1 of the 2 tested rows rest on a direct Terraform")
    assert direct_note({"resources": []}, tmp_path) == []
