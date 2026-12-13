"""Test the reporting boundary separately from receipt verification."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import check_offline_completion as pilot  # noqa: E402


@pytest.fixture
def assessed():
    return {
        "id": "HUB-STD-002", "status": "applies", "target_gap": None,
        "applies_to": ["peer-a", "peer-b"], "result": "passed", "maturity": "passed offline",
        "run": {"status": "passed", "result": "passed", "scope": "offline", "cases": 2,
                "requirement": "HUB-STD-002", "inventory_status": "complete",
                "applies_to": ["peer-a", "peer-b"]},
    }


def test_scoped_offline_result_only(assessed):
    assert pilot.credited(assessed)
    assert pilot.next_step(assessed) == "Retain offline evidence"


@pytest.mark.parametrize("changes", [
    {"status": "stale"}, {"result": "skipped"}, {"status": "unknown"},
    {"status": "failed"}, {"inventory_status": "incomplete"}, {"cases": 0},
    {"cases": True}, {"scope": "azure"}, {"requirement": "HUB-STD-003"},
    {"applies_to": ["peer-a"]},
])
def test_no_partial_or_unrelated_credit(assessed, changes):
    assessed["run"].update(changes)
    assert not pilot.credited(assessed)


@pytest.mark.parametrize("changes", [
    {"run": None}, {"result": "unknown"}, {"status": "excepted"},
    {"target_gap": "no subnets"}, {"maturity": "test present"}, {"applies_to": []},
])
def test_missing_excluded_or_unverified(assessed, changes):
    assessed.update(changes)
    assert not pilot.credited(assessed)


def test_actual_synthetic_release_and_inventory():
    report = pilot.pilot(pilot.FIXTURE_DATE, {})
    assert len(report["resources"]) == 74
    assert len(report["requirements"]) == 25
    assert len(report["excluded"]) == 24
    assert len(report["additional"]) == 1
    assert report["offline_passes"] == 0
    rows = {r["id"]: r for r in report["requirements"]}
    assert rows["GR-001"]["next_step"] == "Add representative targets"
    assert rows["HUB-STD-020"]["next_step"] == "Owner reviews exception"
    assert rows["HUB-STD-007"]["policy_controls"]
    assert pilot.render(report) == pilot.REPORT.read_text(encoding="utf-8")


def test_strict_mode_reports_gaps_and_fails_closed(monkeypatch, capsys):
    monkeypatch.setattr(pilot, "pilot", lambda *_: {"requirements": [{}], "offline_passes": 0})
    assert pilot.main(["--require-evidence"]) == 2
    assert json.loads(capsys.readouterr().out)["offline_passes"] == 0


def test_wrong_digest_cannot_enter_report(tmp_path):
    path = tmp_path / "runs.json"
    path.write_text("{}")
    assert pilot.main(["--runs", str(path), "--runs-sha256", "0" * 64]) == 1
    with pytest.raises(SystemExit):
        pilot.main(["--runs", str(path)])


def test_stale_report_does_not_pass(monkeypatch, tmp_path):
    path = tmp_path / "stale.md"
    path.write_text("stale")
    monkeypatch.setattr(pilot, "REPORT", path)
    monkeypatch.setattr(pilot, "pilot", lambda *_: {})
    monkeypatch.setattr(pilot, "render", lambda _: "new")
    assert pilot.main(["--check"]) == 1
    assert path.read_text() == "stale"


def test_orchestrator_requires_native_and_reviewed_results(monkeypatch):
    import check

    monkeypatch.setattr(check, "CHECKS", [])
    monkeypatch.setattr(check.shutil, "which", lambda _: "/bin/terraform")
    commands = []

    def run(cmd, **kwargs):
        commands.append(cmd)
        return check.subprocess.CompletedProcess(cmd, 2 if "--require-evidence" in cmd else 0)

    monkeypatch.setattr(check.subprocess, "run", run)
    assert check.main(["--pilot", "--runs", "index", "--runs-sha256", "a" * 64]) == 1
    assert commands[0][1:] == ["scripts/check_landing_zone.py"]
    assert commands[1][-4:] == ["--runs", "index", "--runs-sha256", "a" * 64]
    with pytest.raises(SystemExit):
        check.main(["--runs", "index"])


def test_pilot_cannot_pass_with_skipped_tool(monkeypatch):
    import check

    monkeypatch.setattr(check, "CHECKS", [])
    monkeypatch.setattr(check.shutil, "which", lambda _: None)
    monkeypatch.setattr(check.subprocess, "run", lambda cmd, **kw: check.subprocess.CompletedProcess(cmd, 0))
    assert check.main(["--pilot"]) == 2
