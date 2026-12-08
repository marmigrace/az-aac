"""The Azure test workflow's dropdown lists exactly the patterns you can deploy."""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from repo_docs import ROOT, load_yaml  # noqa: E402

WORKFLOW = ROOT / ".github/workflows/azure-test.yml"


def deployable():
    """{pattern: example folder} for buildable patterns that have an Azure test kit."""
    catalogue = load_yaml(ROOT / "architecture/pattern-catalogue.yaml")
    found = {}
    for row in catalogue["patterns"]:
        root = row.get("terraform_root")
        if row.get("maturity") != "buildable" or not root:
            continue
        folder = Path(root).name
        tests = ROOT / "infra/tests/azure"
        if (tests / folder / "run.sh").exists() or (tests / f"{folder}.tfvars.json").exists():
            found[row["name"]] = folder
    return found


def test_dropdown_lists_every_deployable_pattern_and_nothing_else():
    workflow = load_yaml(WORKFLOW)
    on = workflow.get("on") or workflow[True]
    options = on["workflow_dispatch"]["inputs"]["pattern"]["options"]
    assert sorted(options) == sorted(deployable())


def test_each_pattern_maps_to_its_own_example_folder():
    text = WORKFLOW.read_text(encoding="utf-8")
    maps = {json.dumps(json.loads(m), sort_keys=True) for m in re.findall(r"fromJSON\('(\{[^']+\})'\)", text.replace('\\"', '"'))}
    assert maps == {json.dumps(deployable(), sort_keys=True)}
