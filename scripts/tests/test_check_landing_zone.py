"""Exercise offline checks without loading any provider or calling Azure."""

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_landing_zone as check  # noqa: E402


@pytest.fixture
def root(tmp_path, monkeypatch):
    monkeypatch.setattr(check, "ROOT", tmp_path)
    (tmp_path / "main.tf").write_text('''terraform {
  required_providers {
    azapi = { source = "Azure/azapi", version = "~> 2.12" }
    azurerm = { source = "hashicorp/azurerm", version = ">= 4.81" }
  }
}
''')
    (tmp_path / "tests").mkdir()
    for file in check.SUITES:
        (tmp_path / file).write_text('''mock_provider "azapi" {}
mock_provider "azurerm" {}
run "accept" {
  command = plan
  assert {
    condition = output.enabled
    error_message = "Expected enabled"
  }
}
run "reject" {
  command = plan
  expect_failures = [var.value]
}
''')
    return tmp_path


def events(expected):
    yield {"type": "test_abstract", "test_abstract": expected}
    for path, runs in expected.items():
        for name in runs:
            yield {"type": "test_run", "test_run": dict(path=path, run=name, progress="starting")}
            yield {"type": "test_run", "test_run": dict(path=path, run=name, progress="complete", status="pass")}
        yield {"type": "test_file", "test_file": dict(path=path, progress="complete", status="pass")}
    yield {"type": "test_summary", "test_summary": dict(
        status="pass", passed=sum(map(len, expected.values())), failed=0, skipped=0, errored=0
    )}


def encode(rows):
    return "\n".join(json.dumps(row) for row in rows)


def test_current_checkout_has_both_suites():
    found = check.inventory(check.ROOT)
    assert len(found["tests/hub_spoke.tftest.hcl"]) >= 11
    assert len(found["tests/network_composition.tftest.hcl"]) >= 15


def test_discovery_only(root, monkeypatch, capsys):
    monkeypatch.setattr(check, "execute", lambda *_: pytest.fail("must not run Terraform"))
    assert check.main(["--inventory"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert report == {"status": "not run", "tests": {name: ["accept", "reject"] for name in check.SUITES}}


@pytest.mark.parametrize("replacement", [
    '', '# mock_provider "azapi" {}', 'provider "azapi" {}', 'mock_provider "azapi" { alias = "other" }',
    'mock_provider "azapi" { source = "./other" }', 'mock_provider "azapi" {}\nprovider "azurerm" {}',
])
def test_refuse_unmocked_or_external_fixtures(root, replacement):
    file = root / "tests/hub_spoke.tftest.hcl"
    file.write_text(file.read_text().replace('mock_provider "azapi" {}', replacement))
    with pytest.raises(ValueError):
        check.inventory(root)


@pytest.mark.parametrize("extra", [
    'run "empty" { command = apply }', 'run "accept" { expect_failures = [var.x] }',
    'run "other" {\n module { source = "../other" }\n expect_failures = [var.x]\n}',
    'run "other" {\n providers = { azapi = azapi.real }\n expect_failures = [var.x]\n}',
])
def test_refuse_unsupported_runs(root, extra):
    file = root / "tests/network_composition.tftest.hcl"
    file.write_text(file.read_text() + extra)
    with pytest.raises(ValueError):
        check.inventory(root)


def test_refuse_missing_suite_and_backend(root):
    file = root / "tests/network_composition.tftest.hcl"
    file.unlink()
    with pytest.raises(ValueError, match="Both"):
        check.inventory(root)
    (root / "backend.tf").write_text('terraform { backend "azurerm" {} }')
    with pytest.raises(ValueError, match="backend"):
        check.inventory(root)


@pytest.mark.parametrize("mutation", [
    lambda rows: rows[1:],
    lambda rows: rows[:-1],
    lambda rows: rows[:2] + rows[3:],
    lambda rows: rows[:-2] + rows[-1:],
    lambda rows: rows[:3] + rows[2:],
    lambda rows: rows + rows[-1:],
    lambda rows: rows[:2] + [{"type": "diagnostic", "@level": "error"}] + rows[2:],
])
def test_refuse_incomplete_or_repeated_events(root, mutation):
    expected = check.inventory(root)
    with pytest.raises(ValueError):
        check.verify_events(encode(mutation(list(events(expected)))), expected)


@pytest.mark.parametrize("status", ["skip", "fail", "error"])
def test_refuse_nonpassing_run_even_with_green_summary(root, status):
    expected = check.inventory(root)
    rows = list(events(expected))
    rows[2]["test_run"]["status"] = status
    with pytest.raises(ValueError):
        check.verify_events(encode(rows), expected)


def test_refuse_zero_and_disagreeing_totals(root):
    with pytest.raises(ValueError):
        check.verify_events(encode(events({})), {})
    expected = check.inventory(root)
    rows = list(events(expected))
    rows[-1]["test_summary"]["skipped"] = 1
    with pytest.raises(ValueError):
        check.verify_events(encode(rows), expected)


def test_missing_cache_never_initialises(root, monkeypatch):
    monkeypatch.setattr(check.subprocess, "run", lambda *a, **k: pytest.fail("unexpected execution"))
    assert check.main([]) == 1


@pytest.mark.parametrize("fail", [None, "validate", "test"])
def test_local_execution_only(root, monkeypatch, fail):
    (root / ".terraform.lock.hcl").touch()
    (root / ".terraform/modules").mkdir(parents=True)
    (root / ".terraform/modules/modules.json").touch()
    (root / ".terraform/providers").mkdir()
    monkeypatch.setenv("TF_CLI_ARGS_test", "-cloud-run=example")
    monkeypatch.setenv("ARM_SUBSCRIPTION_ID", "never-inherit")
    monkeypatch.setattr(check.shutil, "which", lambda name: "/local/terraform")
    called = []

    def run(args, *, cwd, env, **kwargs):
        assert cwd == root
        assert "TF_CLI_ARGS_test" not in env and "ARM_SUBSCRIPTION_ID" not in env
        assert env["CHECKPOINT_DISABLE"] == "1" and env["TF_INPUT"] == "0"
        called.append(args)
        return subprocess.CompletedProcess(args, int(args[1] == fail), encode(events(check.inventory(root))))

    monkeypatch.setattr(check.subprocess, "run", run)
    assert check.main([]) == int(fail is not None)
    assert called[0] == ["/local/terraform", "validate", "-no-color"]
    if fail != "validate":
        assert called[1] == ["/local/terraform", "test", "-json", *[f"-filter={p}" for p in sorted(check.SUITES)]]
    assert len(called) == (1 if fail == "validate" else 2)


@pytest.mark.parametrize("body", ["expect_failures = []", "assert {}", "expect_failures = null"])
def test_vacuous_checks_cannot_count(root, body):
    file = root / "tests/hub_spoke.tftest.hcl"
    file.write_text(file.read_text() + 'run "empty" { ' + body + ' }')
    with pytest.raises(ValueError):
        check.inventory(root)


@pytest.mark.parametrize("invalid", [False, 0.0, "0"])
def test_counters_must_be_integers(root, invalid):
    expected = check.inventory(root)
    rows = list(events(expected))
    rows[-1]["test_summary"]["skipped"] = invalid
    with pytest.raises(ValueError):
        check.verify_events(encode(rows), expected)


def test_reject_duplicate_result_keys(root):
    expected = check.inventory(root)
    stream = encode(events(expected)).replace('"failed": 0', '"failed": 1, "failed": 0')
    with pytest.raises(ValueError):
        check.verify_events(stream, expected)
