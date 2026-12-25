"""The scheduled drift workflow. Step shell runs with bash, so nothing reaches Azure or GitHub."""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from repo_docs import ROOT, load_yaml  # noqa: E402

SECRETS = ["AAC_DRIFT_CLIENT_ID", "AAC_DRIFT_TENANT_ID", "AAC_DRIFT_SUBSCRIPTION_ID", "AAC_DRIFT_RESOURCE_ID"]
READY = "steps.config.outputs.ready == 'true'"


def job():
    return load_yaml(ROOT / ".github/workflows/drift.yml")["jobs"]["drift"]


def step(name):
    (found,) = [s for s in job()["steps"] if s.get("name") == name]
    return found


def bash(tmp_path, script, env=None, fakes=None):
    """Run a step as GitHub does. fakes maps a command name to the body of a stand-in."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir(exist_ok=True)
    for name, body in (fakes or {}).items():
        (bin_dir / name).write_text(f"#!/bin/sh\n{body}\n")
        (bin_dir / name).chmod(0o755)
    base = {
        "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}",
        "GITHUB_OUTPUT": str(tmp_path / "output"),
        "GITHUB_STEP_SUMMARY": str(tmp_path / "summary"),
        "RUNNER_TEMP": str(tmp_path),
    }
    return subprocess.run(
        ["bash", "-e", "-c", script], cwd=tmp_path, env={**base, **(env or {})}, capture_output=True, text=True
    )


def written(tmp_path, name):
    path = tmp_path / name
    return path.read_text() if path.exists() else ""


def secrets_check(tmp_path, present):
    check = step("Check the drift secrets are set")
    assert check["env"] == {n: f"${{{{ secrets.{n} }}}}" for n in SECRETS}
    return bash(tmp_path, check["run"], {n: ("value-not-to-print" if n in present else "") for n in SECRETS})


def test_no_secrets_is_a_loud_no_op(tmp_path):
    done = secrets_check(tmp_path, [])
    assert done.returncode == 0
    assert written(tmp_path, "output") == "ready=false\n"
    assert "::warning" in done.stdout and "Nothing was checked" in written(tmp_path, "summary")


@pytest.mark.parametrize("missing", SECRETS)
def test_one_missing_secret_fails_and_names_it(tmp_path, missing):
    done = secrets_check(tmp_path, [n for n in SECRETS if n != missing])
    assert done.returncode == 1
    assert missing in done.stdout and "value-not-to-print" not in done.stdout + done.stderr
    assert "ready=true" not in written(tmp_path, "output")


def test_all_secrets_set_goes_on(tmp_path):
    done = secrets_check(tmp_path, SECRETS)
    assert done.returncode == 0 and written(tmp_path, "output") == "ready=true\n"
    assert "value-not-to-print" not in done.stdout + done.stderr


@pytest.mark.parametrize("existing, command", [("", "issue create"), ("7", "issue edit 7")])
def test_drift_opens_one_issue_then_updates_it(tmp_path, existing, command):
    (tmp_path / "drift.md").write_text("| MI-STD-019 | failed |\n")
    fake = f'echo "$@" >> "$RUNNER_TEMP/calls"\n[ "$2" = list ] && echo "{existing}"\nexit 0'
    env = {"SERVICE": "managed-identity", "TITLE": "Drift", "RUN_URL": "https://example.test/run"}
    done = bash(tmp_path, step("Open or update the drift issue")["run"], env, {"gh": fake})
    assert done.returncode == 0, done.stderr
    assert written(tmp_path, "calls").splitlines()[-1].startswith(command)
    assert "MI-STD-019" in written(tmp_path, "issue.md")


def test_sign_in_is_oidc_under_the_drift_environment_with_least_rights():
    assert job()["environment"] == "azure-drift"
    assert job()["permissions"] == {"contents": "read", "issues": "write", "id-token": "write"}
    assert job()["if"] == "vars.AAC_DRIFT_SERVICE != '' && github.ref == 'refs/heads/main'"
    assert job()["runs-on"] == "ubuntu-24.04"
    (login,) = [s for s in job()["steps"] if s.get("uses", "").startswith("azure/login@")]
    pinned = (ROOT / ".github/workflows/azure-test.yml").read_text()
    assert re.fullmatch(r"azure/login@[0-9a-f]{40}", login["uses"]) and login["uses"] in pinned
    assert login["with"] == {
        "client-id": "${{ secrets.AAC_DRIFT_CLIENT_ID }}",
        "tenant-id": "${{ secrets.AAC_DRIFT_TENANT_ID }}",
        "subscription-id": "${{ secrets.AAC_DRIFT_SUBSCRIPTION_ID }}",
    }
    assert login["if"] == READY
    assert step("Check the deployed resource")["if"] == READY
    assert step("Fail the run unless the check passed")["if"] == f"always() && {READY} && steps.drift.outputs.code != '0'"
