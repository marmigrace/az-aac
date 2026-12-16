"""Offline regression cases for dependency disclosure and the #227 binding."""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))

import dependency_inventory as inventory  # noqa: E402

SHA = "1" * 40
FLOW = ".github/workflows/test.yaml"
REQ = "scripts/requirements.txt"


@pytest.fixture
def repo(tmp_path):
    for path, body in [
        (REQ, "PyYAML==6.0.4\n"),
        (FLOW, f"""jobs:
  test:
    runs-on: ubuntu-24.04
    steps:
      - uses: 'actions/checkout@{SHA}'
      - run: "pip install --only-binary=:all: -r scripts/requirements.txt"
      - run: az extension add --name sample --yes
"""),
    ]:
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text(body)
    return tmp_path


def test_pins_do_not_prove_origin_or_transitive_closure(repo):
    rows = inventory.automation(repo)
    assert not rows["errors"]
    assert rows["actions"][0]["commit"] == SHA
    assert rows["actions"][0]["origin"] == "unverified"
    assert rows["python"]["direct"] == [{"name": "pyyaml", "version": "6.0.4", "sha256": []}]
    assert rows["python"]["transitive"] == "unresolved"
    assert rows["python"]["installs"][0]["wheels_only"] is True
    assert rows["extensions"][0]["source"] == "configured index"
    assert rows["extensions"][0]["version"] is None
    assert rows["gaps"]


@pytest.mark.parametrize("ref", ["v4", "main", "0" * 40, SHA[:-1], SHA + "oops", "${{ inputs.ref }}"])
def test_mutable_job_and_step_references_are_errors(repo, ref):
    (repo / FLOW).write_text(f"""jobs:
  reuse:
    uses: org/project/.github/workflows/test.yml@{ref}
  test:
    steps:
      - uses: actions/checkout@{ref}
""")
    errors = inventory.automation(repo)["errors"]
    assert sum("full commit" in error for error in errors) == 2


@pytest.mark.parametrize("body", [
    "", "jobs: {}", "jobs: {x: {steps: []}}", "jobs: [invalid]",
    f"jobs: {{x: {{steps: [{{uses: actions/checkout@v1, uses: actions/checkout@{SHA}}}]}}}}",
    "jobs: {x: {steps: [{uses: 'https://private-token@example.invalid/repo@main'}]}}",
])
def test_malformed_workflows_never_disappear_or_leak(repo, body):
    (repo / FLOW).write_text(body)
    report = inventory.automation(repo)
    assert report["errors"]
    assert "private-token" not in json.dumps(report)


@pytest.mark.parametrize("body", ["", "p>=1", "p==1.*", "p==1.0\nP==2.0",
                                   "-r secret.txt", "p @ https://private-token@example.invalid"])
def test_unsupported_requirements_are_visible_and_redacted(repo, body):
    (repo / REQ).write_text(body)
    report = inventory.automation(repo)
    assert report["errors"]
    assert "private-token" not in json.dumps(report)


def test_missing_inputs_and_symlinks_are_rejected(repo):
    (repo / REQ).unlink()
    assert inventory.automation(repo)["errors"]
    (repo / FLOW).unlink()
    (repo / REQ).write_text("x==1.0")
    assert inventory.automation(repo)["errors"]
    (repo / FLOW).symlink_to(repo / REQ)
    with pytest.raises(ValueError):
        inventory.inputs(repo)


def test_non_default_extension_source_never_exposes_url(repo):
    path = repo / FLOW
    path.write_text(path.read_text().replace("--name sample", "--source https://private-token@example.invalid/ext.whl"))
    report = inventory.automation(repo)
    assert report["errors"]
    assert "private-token" not in json.dumps(report)


def test_inventory_is_bound_to_bytes_even_outside_recognised_fields(repo):
    before = inventory.inputs(repo)
    (repo / FLOW).write_text((repo / FLOW).read_text() + "# changed\n")
    assert inventory.inputs(repo)[FLOW] != before[FLOW]
    for name in ("infra/terraform/examples/one/.terraform/modules/module/main.tf",
                 "infra/terraform/examples/one/private.tfvars", "plan.json", "example.tfstate"):
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("ignored")
        assert name not in inventory.inputs(repo)


def test_real_repository_has_no_structural_regressions():
    report = inventory.build(ROOT)
    assert report["errors"] == []
    assert report["status"] == "incomplete"
    assert report["gaps"]
    assert report["terraform"]["roots"]
    assert all(len(action["commit"]) == 40 for action in report["actions"])
    assert {"terraform", "opa", "python", "node", "gitleaks", "actionlint",
            "@mermaid-js/mermaid-cli", "libxml2-utils"} <= {t["name"] for t in report["tools"]}
    assert any(t["name"] == "gitleaks" and len(t["sha256"]) == 2 for t in report["tools"])
    assert any(e["name"] == "application-insights" for e in report["extensions"])


def test_cli_reports_incomplete_and_rejects_a_changed_digest(tmp_path):
    def run(*args):
        return subprocess.run([sys.executable, str(ROOT / "scripts/dependency_inventory.py"), *args],
                              cwd=tmp_path, capture_output=True, check=False)

    first = run()
    assert first.returncode == 2 and json.loads(first.stdout)["status"] == "incomplete"
    digest = hashlib.sha256(first.stdout).hexdigest()
    assert digest.encode() in first.stderr
    repeat = run("--expect-sha256", digest)
    assert repeat.returncode == 2 and repeat.stdout == first.stdout
    assert run("--expect-sha256", "0" * 64).returncode == 1


@pytest.mark.parametrize("invalid", ['{"providers":{},"providers":{}}', '[]',
                                     '{"archives":{}}', '{"providers":{"p":true}}',
                                     '{"modules":{"m":{"sha256":"../secret"}}}'])
def test_malformed_review_material_cannot_be_used(tmp_path, invalid):
    path = tmp_path / "review.json"
    path.write_text(invalid)
    with pytest.raises(ValueError):
        inventory.read_evidence(path, None)


def test_fictitious_vendor_advisory_holds_matching_revisions(repo):
    # DRILL-001 names only the fictional package sample-widget 1.2.3.
    held = []
    for revision, pin in [("demo-a", "sample-widget==1.2.3"), ("demo-b", "sample-widget==1.2.4"),
                          ("demo-c", "another-widget==1.2.3"), ("demo-d", "sample-widget>=1")]:
        (repo / REQ).write_text(pin)
        report = inventory.automation(repo)
        if report["errors"] or any((p["name"], p["version"]) == ("sample-widget", "1.2.3")
                                   for p in report["python"]["direct"]):
            held.append(revision)
    assert held == ["demo-a", "demo-d"]


def test_unknown_action_source_cannot_borrow_a_known_commit(repo):
    path = repo / FLOW
    path.write_text(path.read_text().replace("actions/checkout", "unfamiliar/checkout"))
    assert any("source" in error for error in inventory.automation(repo)["errors"])


@pytest.mark.parametrize("replace", [
    ("github.com/gitleaks/", "example.invalid/gitleaks/"),
    ('echo "$sum  gitleaks.tar.gz" | sha256sum -c -', "true"),
    ("arch=x64 sum=", "arch=arm64 sum="),
    ("arch=x64 sum=", "arch=x64 sum=zzz"),
])
def test_changed_download_origin_checks_or_tool_pin_fail(repo, replace):
    workflow = """jobs:
  test:
    steps:
      - run: |
          arch=arm64 sum=%s
          arch=x64 sum=%s
          curl -sSfL -o gitleaks.tar.gz "https://github.com/gitleaks/gitleaks/releases/download/v1.0.0/gitleaks_1.0.0_linux_${arch}.tar.gz"
          echo "$sum  gitleaks.tar.gz" | sha256sum -c -
      - uses: actions/checkout@%s
""" % ("a" * 64, "b" * 64, SHA)
    (repo / FLOW).write_text(workflow)
    assert not inventory.automation(repo)["errors"]
    changed = workflow.replace(*replace)
    assert changed != workflow
    (repo / FLOW).write_text(changed)
    assert inventory.automation(repo)["errors"]


def test_runner_inputs_cover_the_actual_harness_and_unconfigured_runner_versions():
    report = inventory.automation(ROOT)
    assert {"git", "az", "jq", "rsync", "gh", "checkov", "opa", "terraform"} <= set(report["runner_tools"])
    assert report["runner_tools"]["az"]["version"] is None
    assert "infra/tests/azure/run.sh" in report["runner_tools"]["az"]["paths"]


def test_offline_module_review_is_bound_to_actual_bytes_and_separate_evidence(tmp_path):
    module = inventory.build(ROOT)["terraform"]["modules"][0]
    key = module["source"] + "@" + module["version"]
    digest = hashlib.sha256(b"example").hexdigest()
    path = tmp_path / "evidence.json"
    path.write_text(json.dumps({"modules": {key: {"sha256": digest}}}))
    archive = tmp_path / digest
    archive.write_bytes(b"example")
    good = inventory.build(ROOT, inventory.read_evidence(path, tmp_path))
    assert good["terraform"]["modules"][0]["content"] == "matched"
    assert good["evidence_sha256"]
    assert good["status"] == "incomplete"
    archive.write_bytes(b"changed")
    bad = inventory.build(ROOT, inventory.read_evidence(path, tmp_path))
    assert bad["status"] == "invalid"
    assert bad["terraform"]["modules"][0]["content"] == "mismatch"


def test_evidence_for_another_release_is_not_silently_ignored():
    report = inventory.build(ROOT, {"modules": {"demo/module/name@1.2.3": {"sha256": "a" * 64}}})
    assert report["status"] == "invalid"
    assert any("unused" in error for error in report["errors"])


@pytest.mark.parametrize("extra", [
    "pip --isolated install x", "npm i something", "az extension update --name ext",
    "apt-get install -y libxml2-utils; apt-get install -y extra",
    "az extension add --name sample --source https://example.invalid/example.whl",
])
def test_unrecognised_install_forms_are_not_credited(repo, extra):
    path = repo / FLOW
    path.write_text(path.read_text() + f"      - run: '{extra}'\n")
    assert inventory.automation(repo)["errors"]


@pytest.mark.parametrize("extra", ["container: demo:latest", "services: {demo: {image: 'demo:latest'}}"])
def test_uninspected_container_dependencies_are_rejected(repo, extra):
    path = repo / FLOW
    path.write_text(path.read_text().replace("    steps:", "    " + extra + "\n    steps:"))
    assert inventory.automation(repo)["errors"]


@pytest.mark.parametrize("version", ["latest", "1.17", ""])
def test_terraform_setup_needs_a_full_version(repo, version):
    (repo / FLOW).write_text(f"""jobs:
  test:
    steps:
      - uses: hashicorp/setup-terraform@{SHA}
        with:
          terraform_version: "{version}"
""")
    assert inventory.automation(repo)["errors"]


def test_missing_download_hash_is_never_replaced_with_a_guessed_value(repo):
    path = repo / FLOW
    path.write_text(path.read_text() + "      - run: curl https://example.invalid/tool\n")
    assert inventory.automation(repo)["errors"]


def _add_install(repo, command):
    path = repo / FLOW
    path.write_text(path.read_text() + f"      - run: \"{command}\"\n")
    return inventory.automation(repo)


def test_exact_pins_matching_requirements_are_accepted_wheels_only(repo):
    rows = _add_install(repo, "pip install --only-binary=:all: pyyaml==6.0.4")
    assert not rows["errors"]
    assert [i["wheels_only"] for i in rows["python"]["installs"]] == [True, True]


@pytest.mark.parametrize("command", [
    "pip install --only-binary=:all: pyyaml",
    "pip install --only-binary=:all: pyyaml>=6.0.4",
    "pip install --only-binary=:all: pyyaml==6.0.*",
    "pip install --only-binary=:all: pyyaml==6.0.3",
    "pip install --only-binary=:all: requests==2.0.0",
    "pip install pyyaml==6.0.4",
    "pip install --only-binary=:all: pyyaml==6.0.4 git+https://example.invalid/x.git",
    "pip install --only-binary=:all: pyyaml==6.0.4 --index-url https://example.invalid/simple",
    "pip install --only-binary=:all: pyyaml==6.0.4; echo x",
])
def test_unpinned_unknown_or_unreviewed_pip_installs_still_fail(repo, command):
    assert _add_install(repo, command)["errors"]
