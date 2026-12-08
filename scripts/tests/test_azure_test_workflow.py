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
        if (ROOT / "infra/tests/azure" / folder / "service.sh").exists():
            found[row["name"]] = folder
    return found


def test_dropdown_lists_all_and_every_deployable_pattern():
    workflow = load_yaml(WORKFLOW)
    on = workflow.get("on") or workflow[True]
    options = on["workflow_dispatch"]["inputs"]["pattern"]["options"]
    assert sorted(options) == sorted(["all", *deployable()])


def test_each_option_runs_its_own_example_folder():
    (raw,) = re.findall(r"fromJSON\('(\{[^']+\})'\)", WORKFLOW.read_text(encoding="utf-8"))
    matrix = json.loads(raw)
    assert sorted(matrix.pop("all")) == sorted(deployable().values())
    assert matrix == {name: [folder] for name, folder in deployable().items()}


def test_services_run_one_at_a_time_and_one_failure_does_not_stop_the_rest():
    strategy = load_yaml(WORKFLOW)["jobs"]["test"]["strategy"]
    assert strategy["max-parallel"] == 1 and strategy["fail-fast"] is False


def steps():
    workflow = load_yaml(WORKFLOW)
    return [step for job in workflow["jobs"].values() for step in job["steps"]]


def step(name):
    found = [s for s in steps() if s.get("name") == name]
    assert len(found) == 1, f"expected one step named {name!r}"
    return found[0]


def test_azure_cli_folder_is_set_before_sign_in():
    names = [s.get("name") or s.get("uses", "") for s in steps()]
    folder = names.index("Use a job-only Azure CLI folder")
    login = next(i for i, n in enumerate(names) if n.startswith("azure/login@"))
    assert folder < login
    assert "AZURE_CONFIG_DIR=$RUNNER_TEMP/" in step("Use a job-only Azure CLI folder")["run"]


def test_leftovers_are_removed_even_after_a_cancel_or_failure():
    backstop = step("Remove anything the test left")
    assert backstop["if"].startswith("always()")
    assert "teardown.sh" in backstop["run"] and "--remove-leftovers" in backstop["run"]
    names = [s.get("name") for s in steps()]
    assert names.index("Remove anything the test left") > names.index("Run the test")


def test_nothing_is_deleted_from_a_group_that_was_not_empty():
    """The backstop deletes everything in the group, so the empty check gates it."""
    names = [s.get("name") for s in steps()]
    assert names.index("Check the test group is empty") < names.index("Run the test")
    assert step("Check the test group is empty")["id"] == "empty"
    assert "steps.empty.outcome == 'success'" in step("Remove anything the test left")["if"]


def test_checks_install_exact_wheels_only():
    run = step("Install checks")["run"]
    assert "--only-binary=:all:" in run
    pins = (ROOT / "scripts/requirements.txt").read_text(encoding="utf-8").split()
    assert pins and all("==" in pin for pin in pins)
