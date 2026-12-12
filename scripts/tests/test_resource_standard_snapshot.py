"""Verify candidate identity, the active workflow contract and its five specialist grants."""

import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

from resource_standard_snapshot import snapshots

WORKFLOW = (ROOT / ".claude/workflows/resource-standard.js").read_text(encoding="utf-8")
READ = {"Read", "Glob", "Grep"}
SNAPSHOT = "Bash(python3 scripts/resource_standard_snapshot.py:*)"
CLAIMS = "Bash(python3 scripts/check_claims.py:*)"
CHECKS = {
    f"Bash(python3 scripts/{script}.py)"
    for script in ("check_links", "check_public_safety", "validate_docs", "check_plain_writing")
}
GRANTS = {
    "author": READ | {"WebFetch", "Write", "Edit", SNAPSHOT, CLAIMS,
                      "Bash(python3 scripts/check_resource_standards.py --write:*)"},
    "domain-reviewer": READ | {"WebFetch"},
    "implementation-reviewer": READ | {"WebFetch"},
    "validation-runner": READ | CHECKS | {SNAPSHOT, CLAIMS, "Bash(python3 scripts/check_resource_standards.py)"},
    "registrar": READ | CHECKS | {
        "Write", "Edit", CLAIMS, "Bash(python3 scripts/check_resource_standards.py:*)",
        "Bash(python3 scripts/check_resource_coverage.py:*)", "Bash(python3 scripts/check.py)",
    },
}


def test_workflow_plan_and_offline_summary_match_repository():
    plans = re.findall(r"docs/[\w/-]+delivery-plan\.md", WORKFLOW)
    assert plans and all((ROOT / path).is_file() for path in plans)
    import check

    n = len(check.CHECKS)
    assert f"offline: '{n} of {n} checks passed'" in WORKFLOW


def test_agent_manifests_and_tool_grants():
    agent_dir = ROOT / ".claude/agents"
    expected = {f"resource-standard-{role}" for role in GRANTS}
    assert {p.stem for p in agent_dir.glob("resource-standard-*.md")} == expected
    for role, allowed in GRANTS.items():
        name = f"resource-standard-{role}"
        assert f"'{name}'" in WORKFLOW
        source = (agent_dir / f"{name}.md").read_text(encoding="utf-8")
        assert source.startswith("---\n") and "\n---\n" in source[4:]
        manifest = yaml.safe_load(source.split("---\n", 2)[1])
        assert set(manifest) == {"name", "description", "tools", "model"}
        assert manifest["name"] == name and manifest["description"].strip()
        assert manifest["model"] == "sonnet"
        assert sorted(tool.strip() for tool in manifest["tools"].split(",")) == sorted(allowed)


def test_cli_hashes_all_three_files_in_request_order(tmp_path):
    slugs = ["z-fixture", "a-fixture"]
    (tmp_path / "scripts").mkdir()
    shutil.copyfile(ROOT / "scripts/resource_standard_snapshot.py", tmp_path / "scripts/resource_standard_snapshot.py")
    for slug in slugs:
        for template in ("architecture/standards/{}.yaml", "architecture/standards/{}.md", "sources/claims/{}.yaml"):
            path = tmp_path / template.format(slug)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(str(path).encode() + b"\r\n")
    output = subprocess.check_output(
        [sys.executable, "scripts/resource_standard_snapshot.py", *slugs], cwd=tmp_path, text=True
    )
    rows = json.loads(output)
    assert [row["slug"] for row in rows] == slugs
    for row in rows:
        slug = row["slug"]
        for field, path in {
            "standard": f"architecture/standards/{slug}.yaml",
            "page": f"architecture/standards/{slug}.md",
            "facts": f"sources/claims/{slug}.yaml",
        }.items():
            assert row[field] == hashlib.sha256((tmp_path / path).read_bytes()).hexdigest()


@pytest.mark.parametrize("slugs", [[], ["a", "a"], ["../bad"], ["a\nb"], ["-a"], ["a/b"]])
def test_snapshot_rejects_invalid_allocations(slugs, tmp_path):
    with pytest.raises(ValueError, match="unique"):
        snapshots(slugs, tmp_path)


def test_snapshot_rejects_missing_empty_and_linked_candidates(tmp_path):
    folder = tmp_path / "architecture/standards"
    folder.mkdir(parents=True)
    path = folder / "test.yaml"
    with pytest.raises(ValueError, match="regular"):
        snapshots(["test"], tmp_path)
    path.write_text("", encoding="utf-8")
    with pytest.raises(ValueError, match="empty"):
        snapshots(["test"], tmp_path)
    path.unlink()
    path.symlink_to(__file__)
    with pytest.raises(ValueError, match="regular"):
        snapshots(["test"], tmp_path)
