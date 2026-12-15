"""Synthetic evidence never attests a deployment."""
import hashlib
import json
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_guardrail_evidence as gate  # noqa: E402

DAY = date(2026, 12, 13)
TARGET = "a" * 64
REV = "b" * 40
SERVICE = "ai/microsoft-foundry"


def packet(root, service=SERVICE):
    result = gate.template(service, REV, TARGET, ai=False)
    for key, row in result["records"].items():
        proof = {"control": key, "revision": REV, "module": service, "target_sha256": TARGET,
                 "status": "verified_end_to_end", "observed": "2026-12-12",
                 "observations": dict.fromkeys(row["checks"], "synthetic test only")}
        (root / (key + ".json")).write_text(json.dumps(proof))
        row.update(
            observed="2026-12-12", expires="2026-12-14",
            status="verified_end_to_end", reviewer="independent examiner",
            sha256=hashlib.sha256((root / (key + ".json")).read_bytes()).hexdigest(),
        )
        row["checks"] = dict.fromkeys(row["checks"], True)
    return result


def assess(root, report, service=SERVICE, ai=False):
    return gate.problems(report, root, service, REV, TARGET, DAY, ai)


def test_requires_every_control_for_ai_including_manually_supplied_ai_scope(tmp_path):
    ai = packet(tmp_path)
    assert len(ai["records"]) == 21
    assert not assess(tmp_path, ai)
    standard = packet(tmp_path, "compute/virtual-machines")
    assert len(standard["records"]) == 12
    assert not assess(tmp_path, standard, "compute/virtual-machines")
    assert assess(tmp_path, standard, "compute/virtual-machines", ai=True)
    for key in ai["records"]:
        bad = {**ai, "records": {k: v for k, v in ai["records"].items() if k != key}}
        assert assess(tmp_path, bad)


@pytest.mark.parametrize("value", [False, None, 1, "pass", [], {}])
def test_requires_positive_boolean_for_each_distinct_check(tmp_path, value):
    report = packet(tmp_path)
    for key, record in report["records"].items():
        checks = record["checks"]
        name = next(iter(checks))
        checks[name] = value
        assert any(key in e for e in assess(tmp_path, report))
        checks[name] = True


@pytest.mark.parametrize("field,value", [
    ("status", "exception"), ("status", "passed_offline"), ("status", "observed_in_azure"),
    ("status", "failed"), ("status", "unknown"), ("status", "not_tested"),
    ("status", "stale"), ("status", "not_applicable"), ("status", "skipped"),
    ("reviewer", "  "), ("observed", "2026-12-14"), ("expires", "2026-12-13"),
    ("observed", "2026-02-30"), ("sha256", "0" * 64), ("checks", {}),
])
def test_no_credit_for_stale_weak_or_invalid_release_evidence(tmp_path, field, value):
    report = packet(tmp_path)
    report["records"]["AI-GR-008"][field] = value
    assert assess(tmp_path, report)


def test_evidence_is_bound_to_target_revision_and_module(tmp_path):
    report = packet(tmp_path)
    for key, val in (("target_sha256", "c"*64), ("revision", "a"*40), ("module", "ai/ai-search")):
        assert assess(tmp_path, {**report, key: val})
    assert assess(tmp_path, {**report, "exception": "waive-all"})
    assert assess(tmp_path, gate.template(SERVICE, REV, TARGET, False))


def test_refuse_missing_changed_empty_or_linked_files(tmp_path):
    report = packet(tmp_path)
    path = tmp_path / "GR-001.json"
    path.unlink()
    assert assess(tmp_path, report)
    path.symlink_to(tmp_path / "GR-002.json")
    report["records"]["GR-001"]["sha256"] = report["records"]["GR-002"]["sha256"]
    assert assess(tmp_path, report)
    path.unlink()
    path.write_bytes(b"")
    report["records"]["GR-001"]["sha256"] = hashlib.sha256(b"").hexdigest()
    assert assess(tmp_path, report)


def test_no_duplicate_decisions_or_unknown_modules():
    with pytest.raises(ValueError):
        gate.read_packet('{"a":true,"a":false}')
    with pytest.raises(ValueError):
        gate.template("other/unlisted", REV, TARGET, False)


def test_cli_rejects_untrusted_digest_even_for_complete_packet(tmp_path):
    data = json.dumps(packet(tmp_path)).encode()
    path = tmp_path / "packet.json"
    path.write_bytes(data)
    args = [str(path), "--revision", REV, "--module", SERVICE, "--target-sha256", TARGET]
    assert gate.main(args + ["--packet-sha256", "0"*64], today=DAY) == 1
    assert gate.main(args + ["--packet-sha256", hashlib.sha256(data).hexdigest()], today=DAY) == 0


@pytest.mark.parametrize("field, value", [
    ("control", "GR-012"), ("target_sha256", "c" * 64), ("module", "ai/ai-search"),
    ("revision", "f" * 40), ("observations", {}), ("observations", {"irrelevant": "x"}),
    ("observed", "2025-12-12"), ("status", "failed"),
])
def test_reject_unrelated_observations_even_if_digest_matches(tmp_path, field, value):
    report = packet(tmp_path)
    path = tmp_path / "GR-001.json"
    proof = json.loads(path.read_bytes())
    proof[field] = value
    path.write_text(json.dumps(proof))
    report["records"]["GR-001"]["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
    assert assess(tmp_path, report)


def test_reject_non_finite_literals_and_duplicate_control_decisions(tmp_path):
    with pytest.raises(ValueError):
        gate.read_packet('{"outcome":NaN}')
    control = tmp_path / "assessment.yaml"
    control.write_text("GR-001:\n  minimum: verified_end_to_end\n  minimum: passed_offline\n")
    with pytest.raises(ValueError, match="duplicate YAML"):
        gate.load_unique_yaml(control)
