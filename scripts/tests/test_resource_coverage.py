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
    assert "| Example | ✓ | 1 | ✓ | ✓ | – | – | 2 | – | 2026-12-08 | ✓ |" in table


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
