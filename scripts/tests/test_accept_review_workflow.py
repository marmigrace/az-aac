"""The accept-review workflow only records a decision the repository owner makes."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from repo_docs import ROOT, load_yaml  # noqa: E402

WORKFLOW = ROOT / ".github/workflows/accept-review.yml"
ALLOWED_PERMISSIONS = {
    "contents": {"read", "write"},
    "issues": {"write"},
    "pull-requests": {"read", "write"},
}


def workflow():
    return load_yaml(WORKFLOW)


def triggers(wf):
    return wf.get("on") or wf[True]


def steps(wf):
    return [step for job in wf["jobs"].values() for step in job["steps"]]


def runs(wf):
    return [step["run"] for step in steps(wf) if "run" in step]


def test_runs_only_by_hand():
    assert list(triggers(workflow())) == ["workflow_dispatch"]


def test_checkbox_is_a_required_boolean():
    box = triggers(workflow())["workflow_dispatch"]["inputs"]["confirmed"]
    assert box["type"] == "boolean"
    assert box["required"] is True


def test_the_run_stops_unless_the_checkbox_is_checked():
    first = steps(workflow())[0]
    assert first["env"]["CONFIRMED"] == "${{ inputs.confirmed }}"
    assert '"$CONFIRMED" = true' in first["run"]
    assert "exit 1" in first["run"]


def test_the_run_stops_unless_the_actor_is_the_repository_owner():
    first = steps(workflow())[0]
    assert first["env"]["ACTOR"] == "${{ github.actor }}"
    assert first["env"]["OWNER"] == "${{ github.repository_owner }}"
    assert '"$ACTOR" = "$OWNER"' in first["run"]


def test_the_checks_run_before_anything_is_checked_out_or_accepted():
    wf = workflow()
    first = steps(wf)[0]
    assert "uses" not in first
    assert not any("--accept" in run for run in [first["run"]])


def test_the_target_is_checked_against_an_allow_list_before_use():
    first = steps(workflow())[0]
    assert first["env"]["TARGET"] == "${{ inputs.target }}"
    assert '[[ "$TARGET" =~ ' in first["run"]
    assert "^architecture/patterns/" in first["run"]
    assert "^infra/terraform/modules/" in first["run"]
    assert "^architecture/runbooks/" in first["run"]


def run_first_step(target):
    """Run the first step's script as the owner on the default branch with the box ticked."""
    env = {
        "PATH": "/usr/bin:/bin",
        "ACTOR": "owner",
        "OWNER": "owner",
        "REF": "refs/heads/main",
        "DEFAULT_REF": "refs/heads/main",
        "CONFIRMED": "true",
        "TARGET": target,
    }
    return subprocess.run(
        ["bash", "-c", steps(workflow())[0]["run"]], env=env, capture_output=True, text=True
    )


@pytest.mark.parametrize(
    "target",
    [
        "nothing-is-pending",
        "",
        "scripts/check.py",
        "../infra/terraform/modules/a/b",
        "infra/terraform/modules/a/b/c",
        "infra/terraform/modules/A/b",
        "architecture/patterns/x/y.txt",
        "architecture/runbooks/a/b.md",
        "architecture/runbooks/x.md; echo hi",
    ],
)
def test_a_target_outside_the_allow_list_is_refused_whatever_the_dropdown_says(target):
    result = run_first_step(target)
    assert result.returncode == 1
    assert "The target must be" in result.stdout


@pytest.mark.parametrize(
    "target",
    [
        "architecture/patterns/x/y.md",
        "infra/terraform/modules/a/b",
        "architecture/runbooks/x.md",
    ],
)
def test_a_target_in_the_allow_list_passes_the_first_step(target):
    assert run_first_step(target).returncode == 0


def test_inputs_never_appear_inside_a_shell_script():
    for run in runs(workflow()):
        assert "${{" not in run, run


def test_every_use_of_the_target_is_quoted():
    for run in runs(workflow()):
        for line in run.splitlines():
            for match in re.finditer(r"\$\{?TARGET\b", line):
                assert line[: match.start()].count('"') % 2 == 1, line


def test_no_step_pushes_to_main_or_the_default_branch():
    pushes = [
        line
        for run in runs(workflow())
        for line in run.splitlines()
        if "git push" in line
    ]
    assert pushes, "the workflow must push its branch"
    for line in pushes:
        assert "refs/heads/$BRANCH" in line, line
        assert not re.search(r"\b(main|master)\b|--force|-f\b|DEFAULT_BRANCH", line), line
    for run in runs(workflow()):
        assert "git merge" not in run and "gh pr merge" not in run


def test_the_branch_name_is_new_and_not_the_default_branch():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert re.search(r"BRANCH: .*\$\{\{ github.run_id \}\}", text)


def test_only_the_reviewed_register_is_committed():
    adds = [line for run in runs(workflow()) for line in run.splitlines() if "git add" in line]
    assert adds == ["git add scripts/requirements_reviewed.json"]
    assert "git commit -a" not in "\n".join(runs(workflow()))


def test_the_pull_request_is_a_draft_that_starts_with_closes():
    text = "\n".join(runs(workflow()))
    assert "gh pr create" in text and "--draft" in text
    assert re.search(r"Closes #%s", text)


def test_the_script_is_chosen_by_path():
    text = "\n".join(runs(workflow()))
    assert "check_pattern_standards.py --accept" in text
    assert "check_traceability.py --accept" in text


def test_there_is_no_issue_input_and_the_form_asks_only_for_target_and_box():
    inputs = triggers(workflow())["workflow_dispatch"]["inputs"]
    assert sorted(inputs) == ["confirmed", "target"]


def test_one_issue_is_opened_per_run_with_the_target_passed_through_env():
    step = next(s for s in steps(workflow()) if s.get("id") == "issue")
    assert step["env"]["TARGET"] == "${{ inputs.target }}"
    assert 'gh issue create --title "Record review of $TARGET"' in step["run"]
    assert "<!-- raised-by: intake -->" in step["run"]
    assert "RUN_URL" in step["env"] and "github.run_id" in step["env"]["RUN_URL"]
    assert step["run"].count("gh issue create") == 1


def test_the_pull_request_closes_the_issue_that_run_opened():
    wf = workflow()
    names = [s.get("id") for s in steps(wf)]
    pr = next(s for s in steps(wf) if "gh pr create" in s.get("run", ""))
    assert pr["env"]["ISSUE"] == "${{ steps.issue.outputs.number }}"
    assert names.index("issue") < steps(wf).index(pr)


def test_permissions_are_no_broader_than_contents_issues_and_pull_requests_write():
    wf = workflow()
    blocks = [wf.get("permissions")] + [job.get("permissions") for job in wf["jobs"].values()]
    assert any(block for block in blocks), "set permissions explicitly"
    for block in blocks:
        for scope, level in (block or {}).items():
            assert level in ALLOWED_PERMISSIONS.get(scope, set()), f"{scope}: {level}"
    for job in wf["jobs"].values():
        assert job["permissions"] == {"contents": "write", "issues": "write", "pull-requests": "write"}


def test_every_action_is_pinned_to_a_full_sha():
    used = [step["uses"] for step in steps(workflow()) if "uses" in step]
    assert used
    for action in used:
        assert re.fullmatch(r"[\w./-]+@[0-9a-f]{40}", action), action


def record_step():
    return next(step for step in steps(workflow()) if step.get("name") == "Record the review")


def test_the_record_step_does_not_abort_on_the_scripts_exit_code():
    # --accept saves the file, then checks the whole repository and exits 1 if
    # any other module fails. That final code must not stop the step.
    run = record_step()["run"]
    for line in run.splitlines():
        if re.search(r"python scripts/\w+\.py --accept", line):
            assert "|| status=$?" in line, line


def test_the_record_step_fails_when_the_register_is_unchanged():
    run = record_step()["run"]
    assert 'git status --porcelain' in run
    assert '"$changed" = " M scripts/requirements_reviewed.json"' in run
    assert "::error::" in run
    assert "tail" in run, "the error must include the script's last output"


def test_the_record_step_checks_the_target_entry_is_in_the_register():
    step = record_step()
    assert step["env"]["TARGET"] == "${{ inputs.target }}"
    run = step["run"]
    assert "python -c" in run
    assert 'os.environ["TARGET"]' in run
    assert "requirements_reviewed.json" in run.split("python -c", 1)[1]
