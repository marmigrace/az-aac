import copy
import hashlib
import importlib.util
import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("external_pilot", ROOT / "scripts/check_external_azure_skills_pilot.py")
pilot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pilot)
RECORD = yaml.safe_load((ROOT / pilot.RECORD).read_text())
SCHEMA = json.loads((ROOT / pilot.SCHEMA).read_text())


def validate(record, marks=None, exists=lambda path: True):
    return pilot.validate(record, SCHEMA, RECORD["reviewed_requirements"] if marks is None else marks, exists)


def test_candidate_record_passes():
    assert validate(RECORD) == []


def test_claimed_live_access_or_approval_fails():
    for changes in ({"live_access": True}, {"changes_authorised": True}, {"status": "approved"},
                    {"assistant_evaluation": "PASS"}, {"azure_verification": "PASS"}, {"source_approval": "approved"}):
        assert validate(RECORD | changes)


def test_requirement_drift_fails():
    marks = RECORD["reviewed_requirements"] | {"EH-STD-004": "000000000000"}
    assert validate(RECORD, marks)


def test_unknown_or_missing_requirement_mapping_fails():
    for ids in ([], ["EH-STD-999"]):
        record = copy.deepcopy(RECORD)
        next(r for r in record["findings"] if r["disposition"] == "reject-conflict")["requirements"] = ids
        assert validate(record)


def test_missing_service_or_security_boundary_fails():
    for disposition in ("reject-live", "reject-conflict", "source-gap", "out-of-scope"):
        record = copy.deepcopy(RECORD)
        record["findings"] = [row for row in record["findings"] if row["disposition"] != disposition]
        assert validate(record)


def test_duplicate_finding_or_unsafe_path_fails():
    record = copy.deepcopy(RECORD)
    record["findings"].append(record["findings"][0])
    assert validate(record)
    record = copy.deepcopy(RECORD)
    record["findings"][0]["evidence_paths"] = ["../outside.md"]
    assert validate(record)
    assert validate(RECORD, exists=lambda path: False)


def synthetic_lock(record):
    upstream = record["upstream"]
    return {"schema": "external-skills-lock/1", "source": upstream["repository"], "commit": upstream["commit"],
            "licence": {"spdx": upstream["licence"]}, "skills": {upstream["skill"]: {
                "tree": upstream["tree"], "skill_blob": upstream["blob"], "path": upstream["path"].removesuffix("/SKILL.md"),
                "policy": record["public_lock"]["policy"]}}}


def test_lock_exact_bytes_and_source_binding():
    record = copy.deepcopy(RECORD)
    lock = synthetic_lock(record)
    data = json.dumps(lock).encode()
    record["public_lock"]["sha256"] = hashlib.sha256(data).hexdigest()
    assert pilot.lock_errors(record, data) == []
    assert pilot.lock_errors(record, data + b" ")
    lock["commit"] = "0" * 40
    bad = json.dumps(lock).encode()
    record["public_lock"]["sha256"] = hashlib.sha256(bad).hexdigest()
    assert pilot.lock_errors(record, bad)


def test_lock_does_not_grant_deployment():
    record = copy.deepcopy(RECORD)
    lock = synthetic_lock(record)
    lock["skills"][record["upstream"]["skill"]]["policy"] = "restricted"
    data = json.dumps(lock).encode()
    record["public_lock"]["sha256"] = hashlib.sha256(data).hexdigest()
    assert pilot.lock_errors(record, data)


def test_repository_pilot_matches_current_standard():
    # In the full repository this uses the existing wording contract and real paths.
    _, errors = pilot.repository_result(ROOT)
    assert errors == []
