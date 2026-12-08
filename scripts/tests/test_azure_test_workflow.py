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


EVENT_HUBS = "inputs.pattern == 'integration-eventhubs-private'"


def steps():
    workflow = load_yaml(WORKFLOW)
    return [step for job in workflow["jobs"].values() for step in job["steps"]]


def step(name):
    found = [s for s in steps() if s.get("name") == name]
    assert len(found) == 1, f"expected one step named {name!r}"
    return found[0]


def test_event_hubs_plan_or_destroy_fails_before_anything_else():
    first = steps()[0]
    assert first["name"] == "Event Hubs runs only as apply"
    assert EVENT_HUBS in first["if"] and "inputs.action != 'apply'" in first["if"]
    assert "exit 1" in first["run"]


def test_azure_cli_folder_is_set_before_sign_in():
    names = [s.get("name") or s.get("uses", "") for s in steps()]
    folder = names.index("Use a job-only Azure CLI folder")
    login = next(i for i, n in enumerate(names) if n.startswith("azure/login@"))
    assert folder < login
    assert "AZURE_CONFIG_DIR=$RUNNER_TEMP/" in step("Use a job-only Azure CLI folder")["run"]


def test_leftovers_are_removed_even_after_a_cancel_or_failure():
    backstop = step("Remove anything the test left")
    assert backstop["if"].startswith("always()") and EVENT_HUBS in backstop["if"]
    assert "teardown.sh" in backstop["run"] and "--remove-leftovers" in backstop["run"]
    names = [s.get("name") for s in steps()]
    assert names.index("Remove anything the test left") > names.index("Run the Event Hubs test")


def test_checks_install_exact_wheels_only():
    run = step("Install checks")["run"]
    assert "--only-binary=:all:" in run
    pins = (ROOT / "scripts/requirements.txt").read_text(encoding="utf-8").split()
    assert pins and all("==" in pin for pin in pins)
