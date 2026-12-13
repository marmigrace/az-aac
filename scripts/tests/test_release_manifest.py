import copy
import datetime
import json
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_overlay  # noqa: E402
import dependency_inventory  # noqa: E402
import release_manifest as release  # noqa: E402
from repo_docs import ROOT, load_yaml  # noqa: E402

AS_OF = datetime.date(2026, 12, 12)
DEFINITION = ROOT / "architecture/releases/azure-foundation.yaml"


@pytest.fixture(scope="module")
def index():
    return check_overlay.Index()


@pytest.fixture(scope="module")
def manifest(index):
    status, messages, files = release.build(DEFINITION, index, AS_OF)
    assert (status, messages) == ("VALID", [])
    return json.loads(files["manifest.json"])


def write_definition(tmp_path, edit):
    data = copy.deepcopy(load_yaml(DEFINITION))
    edit(data)
    path = tmp_path / "release.yaml"
    path.write_text(json.dumps(data))
    return path


def test_the_committed_manifest_and_matrix_are_current(index):
    _, _, files = release.build(DEFINITION, index, AS_OF)
    for name, text in files.items():
        assert (ROOT / "architecture/releases/azure-foundation" / name).read_text(encoding="utf-8") == text, name


def test_no_historical_readback_or_control_is_a_current_pass(manifest):
    for row in manifest["requirements"]:
        assert row["maturity"] in {"guidance", "implemented", "test present"}
        assert row["run"] is None
        assert row["result"] in {"missing", "unknown", "excepted"}
    assert manifest["maturity"]["deployment"] == "unknown"
    assert manifest["maturity"]["requirements"]["passed offline"] == 0


def test_histories_exceptions_and_claim_ownership_are_separate(manifest):
    rows = {r["id"]: r for r in manifest["requirements"]}
    assert rows["HUB-STD-020"]["result"] == "excepted"
    assert rows["HUB-STD-002"]["result"] == "unknown"
    assert rows["HUB-STD-002"]["azure_outcome"].startswith("passed (hub side")
    assert rows["VNET-STD-002"]["result"] == "unknown"
    assert "not this composition" in rows["VNET-STD-002"]["azure_outcome"]
    docs = manifest["source"]["documents"]
    assert docs["architecture/standards/hub-spoke-platform.md"]["quotation"] == "unchecked"
    pattern = docs[manifest["source"]["pattern"]]
    assert pattern == {"facts": "sources/claims/pattern-hub-spoke-platform.yaml", "quotation": "unchecked", "issues": []}
    assert docs["architecture/standards/hub-spoke-platform.md"]["facts"] == "sources/claims/hub-spoke-platform.yaml"


def test_no_requirement_is_called_end_to_end_verified(manifest):
    assert manifest["maturity"]["end_to_end_verified"] == 0
    assert {r["maturity"] for r in manifest["requirements"]} <= set(release.LEVELS)


def test_the_live_test_is_not_run_and_the_release_is_offline_only(manifest):
    assert manifest["live_test"]["status"] == "NOT RUN"
    assert "No end-to-end test" in manifest["maturity"]["statement"]


def test_azure_outcomes_are_read_from_the_evidence_file(manifest):
    rows = {r["id"]: r for r in manifest["requirements"]}
    assert rows["HUB-STD-002"]["maturity"] == "test present"
    assert rows["HUB-STD-002"]["azure_evidence"] == "infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md"
    assert rows["HUB-STD-016"]["maturity"] == "guidance"
    assert rows["HUB-STD-016"]["azure_outcome"].startswith("not checked as built")


def test_every_pillar_is_present_with_a_status(manifest):
    assert set(manifest["pillars"]) == set(release.PILLARS.values())
    assert all(p["status"] in {"GAP", "PARTIAL", "NOT RUN"} for p in manifest["pillars"].values())


def test_pins_come_from_the_lock_file_and_module(manifest):
    lock = (ROOT / "infra/terraform/environments/reference-landing-zone/.terraform.lock.hcl").read_text()
    for name, version in manifest["pins"]["providers"].items():
        assert f'provider "registry.terraform.io/{name}" {{\n  version     = "{version}"' in lock
    module = (ROOT / "infra/terraform/modules/networking/virtual-network/main.tf").read_text()
    assert manifest["pins"]["avm_modules"]
    assert all(f'version = "{v}"' in module for v in manifest["pins"]["avm_modules"].values())


def test_a_missing_pillar_note_fails(index, tmp_path):
    path = write_definition(tmp_path, lambda d: d["pillar_notes"].pop("Reliability"))
    status, messages, files = release.build(path, index, AS_OF)
    assert status == "FAIL" and files is None and "Reliability has no note" in messages[0]


def test_a_missing_live_test_plan_fails(index, tmp_path):
    path = write_definition(tmp_path, lambda d: d.update(live_test_plan="architecture/releases/nope.md"))
    status, _, files = release.build(path, index, AS_OF)
    assert status == "FAIL" and files is None


def test_a_blocked_overlay_gives_no_manifest(index, tmp_path):
    path = write_definition(tmp_path, lambda d: d.update(overlay="overlay/example"))
    status, messages, files = release.build(path, index, AS_OF)
    assert status == "BLOCKED" and files is None and messages


def test_an_expired_exception_stops_the_release(index):
    status, messages, files = release.build(DEFINITION, index, datetime.date(2027, 7, 1))
    assert status == "FAIL" and files is None
    assert any("ORG-EXC-001 expired" in m for m in messages)


def test_the_as_built_parser_reads_only_requirement_rows():
    text = "| Requirement | Outcome |\n| --- | --- |\n| HUB-STD-002 | passed |\n| 6 | lock | SKIP | x |\n"
    assert release.as_built(text) == {"HUB-STD-002": "passed"}


def with_proof(index, monkeypatch, standard, **change):
    """Point the capability row for a standard at changed proof data."""
    rows = copy.deepcopy(index.capabilities)
    row = next(r for r in rows.values() if r.get("standard") == standard)
    for key, value in change.items():
        if key in ("evidence", "result"):
            row["azure_proof"][key] = value
        else:
            row[key] = value
    monkeypatch.setattr(index, "capabilities", rows)


HUB = "architecture/standards/hub-spoke-platform.yaml"
ROOT_TF = "infra/terraform/environments/reference-landing-zone"


def test_a_kit_that_builds_another_root_does_not_count(index, monkeypatch):
    _, outcomes, note = release.evidence_for("architecture/standards/virtual-network.yaml", index, ROOT_TF)
    assert outcomes == {} and "not this composition" in note
    with_proof(index, monkeypatch, HUB, kit="virtual-network")
    _, outcomes, note = release.evidence_for(HUB, index, ROOT_TF)
    assert outcomes == {} and "not this composition" in note


def test_a_missing_evidence_file_is_named_not_hidden(index, monkeypatch):
    with_proof(index, monkeypatch, HUB, evidence="infra/tests/azure/hub-spoke-platform/evidence-1999-01-01.md")
    _, outcomes, note = release.evidence_for(HUB, index, ROOT_TF)
    assert outcomes == {} and "is missing" in note


def test_a_run_without_result_pass_does_not_count(index, monkeypatch, tmp_path):
    text = (ROOT / "infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md").read_text()
    failed = tmp_path / "evidence-fail.md"
    failed.write_text(text.replace("RESULT: PASS", "RESULT: FAIL"))
    monkeypatch.setattr(index, "root", tmp_path)
    with_proof(index, monkeypatch, HUB, evidence=failed.name)
    _, outcomes, note = release.evidence_for(HUB, index, ROOT_TF)
    assert outcomes == {} and "does not record RESULT: PASS" in note


def test_the_release_reports_its_weakest_must(manifest):
    musts = [r for r in manifest["requirements"] if r["level"] == "must"]
    weakest = min(release.LEVELS.index(r["maturity"]) for r in musts)
    assert manifest["maturity"]["lowest_must"] == weakest
    assert weakest < release.LEVELS.index("passed offline")


# A2. These receipts and dependency reports are entirely synthetic.
RID = "HUB-STD-002"


def example(tmp_path):
    import subprocess

    root = tmp_path
    paths = {
        "architecture/standards/example.yaml": "requirements:\n- id: HUB-STD-002\n  statement: Check both ends.\n- id: HUB-STD-003\n  statement: Other.",
        "architecture/models/network.yaml": "model",
        "overlay/example/organisation.yaml": "overlay",
        f"{ROOT_TF}/main.tf": "root",
        f"{ROOT_TF}/.terraform.lock.hcl": 'provider "registry.terraform.io/example/fixture" { version = "1.0.0" }',
        "infra/terraform/modules/networking/virtual-network/main.tf": "module",
        "infra/policy-as-code/opa/vnet/HUB_STD_002.rego": "control",
        "infra/policy-as-code/opa/vnet/HUB_STD_007.rego": "shared helper",
        f"{ROOT_TF}/tests/hub.tftest.hcl": "test",
        "scripts/requirements.txt": "dependencies",
    }
    for name, value in paths.items():
        file = root / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(value)
    subprocess.run(["git", "init", "-q"], cwd=root, check=True)
    revision = save(root)
    req = {"id": RID, "source": "architecture/standards/example.yaml",
           "applies_to": ["hub-spoke-a", "hub-spoke-b"], "status": "applies",
           "policy_controls": ["infra/policy-as-code/opa/vnet/HUB_STD_002.rego"],
           "proven_by": [f"{ROOT_TF}/tests/hub.tftest.hcl"]}
    context = {"root": ROOT_TF, "model": "architecture/models/network.yaml",
               "overlay": "overlay/example/organisation.yaml", "release": "foundation@1",
               "modules": ["networking/virtual-network"]}
    binding = release.binding(root, req, context)
    report = {"schema": "az-aac/dependency-inventory/v1", "status": "complete",
              "errors": [], "gaps": [],
              "inputs": {**binding["dependencies"], **binding["inputs"]},
              "terraform": {"platforms": ["linux_amd64"], "modules": [], "roots": [{
                  "path": ROOT_TF, "lock_sha256": binding["dependencies"][f"{ROOT_TF}/.terraform.lock.hcl"],
                  "providers": [{"source": "registry.terraform.io/example/fixture", "version": "1.0.0",
                                 "platforms": {"linux_amd64": "matched"}}]}]}}
    inv = root / "inventory.json"
    inv.write_bytes(dependency_inventory.canonical(report))
    record = dict(binding, schema="az-aac/requirement-run/v1", tested_revision=revision,
                  date="2026-12-11", result="passed", scope="offline", cases=2,
                  observations={target: "test" for target in req["applies_to"]},
                  check=req["proven_by"][0],
                  inventory="inventory.json", inventory_sha256=release.digest(inv.read_bytes()))
    return req, context, record


@pytest.fixture
def complete_example(tmp_path, monkeypatch):
    """Simulate a future complete verifier result. The real inventory has gaps."""
    fixture = example(tmp_path)
    fresh = json.loads((tmp_path / "inventory.json").read_bytes())
    monkeypatch.setattr(dependency_inventory, "build", lambda root: fresh)
    return fixture


def save(root):
    import subprocess

    def run(*args):
        env = dict(os.environ, GIT_AUTHOR_DATE="2026-12-11T12:00:00Z",
                   GIT_COMMITTER_DATE="2026-12-11T12:00:00Z")
        return subprocess.check_output(["git", *args], cwd=root, text=True, env=env).strip()

    run("add", "-A")
    run("-c", "user.name=test", "-c", "user.email=t@example.com", "commit", "-qm", "fixture")
    return run("rev-parse", "HEAD")


def assess(root, req, context, record, *, observed=False):
    path = root / "receipt.json"
    path.write_text(json.dumps(record))
    ref = {"evidence": path.name, "sha256": release.digest(path.read_bytes())}
    if observed:
        proof = root / "observation.json"
        proof.write_text(json.dumps({"schema": "az-aac/observation/v1", "receipt_sha256": ref["sha256"],
                                     "check": record["check"], "targets": dict.fromkeys(record["applies_to"], "passed")}))
        ref["observation"] = {"evidence": proof.name, "sha256": release.digest(proof.read_bytes())}
    return release.assess_run(root, req, context, ref, AS_OF)


def test_an_executable_file_does_not_imply_a_pass():
    req = {"proven_by": ["infra/example/tests/a.tftest.hcl"]}
    assert release.stage(req, "missing") == "test present"
    assert release.stage({"set_by": ROOT_TF}, "missing") == "implemented"
    assert release.stage({"policy_controls": ["policy.rego"]}, "missing") == "implemented"


@pytest.mark.parametrize("result", ["failed", "skipped"])
def test_a_non_pass_stays_visible(tmp_path, result):
    req, context, record = example(tmp_path)
    record.update(result=result, cases=0, observations={})
    run = assess(tmp_path, req, context, record)
    assert run["status"] == result
    assert release.stage(req, run["status"]) == "test present"


@pytest.mark.parametrize("change", [
    {"root": "other"}, {"requirement": "HUB-STD-003"}, {"applies_to": ["hub-spoke-a"]},
    {"release": "other@2"}, {"scope": "deployment"}, {"date": "2099-12-11"},
    {"cases": 0}, {"cases": True}, {"result": "passed with failures"},
    {"tested_revision": "abcd"}, {"inventory_sha256": "0" * 64}, {"secret": "unexpected"},
])
def test_wrong_scope_zero_coverage_and_unbound_receipts_are_rejected(tmp_path, change):
    req, context, record = example(tmp_path)
    record.update(change)
    with pytest.raises(ValueError):
        assess(tmp_path, req, context, record)


@pytest.mark.parametrize("scope,level", [
    ("offline", "passed offline"), ("azure", "observed in Azure"), ("end_to_end", "verified end to end"),
])
def test_scoped_result_cannot_certify_a_deployment(tmp_path, complete_example, scope, level):
    req, context, record = complete_example
    if scope != "offline":
        kind = "readback" if scope == "azure" else "traffic"
        record.update(scope=scope, check=kind, observations={k: kind for k in req["applies_to"]})
    run = assess(tmp_path, req, context, record, observed=scope != "offline")
    assert run["status"] == "passed" and run["inventory_status"] == "complete"
    assert release.stage(req, run["status"], scope) == level
    assert run["tested_revision"] == record["tested_revision"]


@pytest.mark.parametrize("path", [
    f"{ROOT_TF}/.terraform.lock.hcl", f"{ROOT_TF}/main.tf",
    "infra/terraform/modules/networking/virtual-network/main.tf",
    "infra/policy-as-code/opa/vnet/HUB_STD_002.rego",
    "infra/policy-as-code/opa/vnet/HUB_STD_007.rego",
    f"{ROOT_TF}/tests/hub.tftest.hcl", "scripts/requirements.txt",
    "overlay/example/organisation.yaml",
])
def test_scoped_edits_invalidate_the_run(tmp_path, path):
    req, context, record = example(tmp_path)
    (tmp_path / path).write_text("changed")
    save(tmp_path)
    assert assess(tmp_path, req, context, record)["status"] == "stale"


def test_only_changed_requirement_invalidates_proof(tmp_path, complete_example):
    req, context, record = complete_example
    path = tmp_path / req["source"]
    path.write_text(path.read_text().replace("Other.", "Different."))
    save(tmp_path)
    assert assess(tmp_path, req, context, record)["status"] == "passed"
    path.write_text(path.read_text().replace("both ends", "one end"))
    save(tmp_path)
    assert assess(tmp_path, req, context, record)["status"] == "stale"


def test_conflicting_observations_and_bad_digests_are_rejected(tmp_path):
    req, context, record = example(tmp_path)
    receipt = tmp_path / "evidence.json"
    receipt.write_text(json.dumps(record))
    with pytest.raises(ValueError):
        release.assess_run(tmp_path, req, context, {"evidence": "evidence.json", "sha256": "0" * 64}, AS_OF)
    with pytest.raises(ValueError):
        release.as_built("| HUB-STD-002 | failed |\n| HUB-STD-002 | passed |\n")


def test_unmatched_receipt_and_review_expiry_stop_generation(index):
    status, messages, files = release.build(DEFINITION, index, AS_OF, {"BAD-STD-009": {}})
    assert status == "FAIL" and "unmatched" in str(messages) and files is None
    status, messages, files = release.build(DEFINITION, index, datetime.date(2027, 6, 9))
    assert status == "FAIL" and "review" in str(messages) and files is None


def test_duplicate_or_contradictory_results_never_win_by_file_order(index, monkeypatch):
    text = (ROOT / "infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md").read_text()
    with monkeypatch.context() as m:
        real = Path.read_text
        m.setattr(Path, "read_text", lambda p, *a, **k: text + "\nRESULT: FAIL\n"
                  if p.name == "evidence-2026-12-11.md" else real(p, *a, **k))
        _, outcomes, note = release.evidence_for(HUB, index, ROOT_TF)
    assert outcomes == {} and note


def test_different_or_missing_inventory_binding(tmp_path):
    req, context, record = example(tmp_path)
    path = tmp_path / "inventory.json"
    data = json.loads(path.read_bytes())
    data["terraform"]["roots"][0]["path"] = "another/root"
    path.write_text(json.dumps(data))
    record["inventory_sha256"] = release.digest(path.read_bytes())
    with pytest.raises(ValueError):
        assess(tmp_path, req, context, record)


def test_unavailable_history_is_not_a_failed_run(tmp_path):
    req, context, record = example(tmp_path)
    record["tested_revision"] = "0" * 40
    run = assess(tmp_path, req, context, record)
    assert run["status"] == "unknown" and run["result"] == "passed"


def test_release_binds_shipped_bytes_and_only_relevant_controls(tmp_path, complete_example):
    req, context, record = complete_example
    for key in ["inputs", "controls", "dependencies"]:
        with pytest.raises(ValueError):
            assess(tmp_path, req, context, dict(record, **{key: {}}))
    (tmp_path / "infra/policy-as-code/opa/vnet/HUB_STD_008.rego").write_text("unrelated")
    save(tmp_path)
    assert assess(tmp_path, req, context, record)["status"] == "passed"


def test_incomplete_dependency_provenance_retains_result_without_promotion(tmp_path):
    req, context, record = example(tmp_path)
    path = tmp_path / "inventory.json"
    report = json.loads(path.read_bytes())
    report.update(status="incomplete", gaps=["unresolved dependency"])
    path.write_text(json.dumps(report))
    record.update(inventory_sha256=release.digest(path.read_bytes()))
    result = assess(tmp_path, req, context, record)
    assert result["status"] == "unknown" and result["result"] == "passed"


def test_relabelling_an_offline_check_does_not_prove_connectivity(tmp_path):
    req, context, record = example(tmp_path)
    for change in ({"scope": "end_to_end"}, {"scope": "azure"}, {"cases": 1}):
        with pytest.raises(ValueError):
            assess(tmp_path, req, context, dict(record, **change))


def test_design_policy_tests_are_also_part_of_the_binding(manifest):
    for row in manifest["requirements"]:
        if row["id"].startswith("GR-"):
            assert row["maturity"] == "test present"
            assert any(t.endswith("_test.rego") for t in row["tests"])


def test_duplicate_or_unpinned_run_index_stops_the_cli(tmp_path):
    path = tmp_path / "reviewed.json"
    path.write_text('{"HUB-STD-002": {}, "HUB-STD-002": {}}')
    args = [str(DEFINITION), "--runs", str(path)]
    with pytest.raises(SystemExit):
        release.main(args)
    assert release.main(args + ["--runs-sha256", release.digest(path.read_bytes())]) == 1
    path.write_text("{}")
    assert release.main(args + ["--runs-sha256", "d" * 64]) == 1


def test_receipt_cannot_predate_the_tested_revision(tmp_path):
    req, context, record = example(tmp_path)
    with pytest.raises(ValueError):
        assess(tmp_path, req, context, dict(record, date="1999-01-01"))


def test_guide_without_an_executable_check_cannot_pass_offline(tmp_path):
    req, context, record = example(tmp_path)
    req.update(proven_by=[], policy_controls=[])
    record.update(release.binding(tmp_path, req, context))
    with pytest.raises(ValueError):
        assess(tmp_path, req, context, record)


def test_inventory_cannot_disagree_about_the_test_input(tmp_path):
    req, context, record = example(tmp_path)
    path = tmp_path / "inventory.json"
    report = json.loads(path.read_bytes())
    report["inputs"][req["proven_by"][0]] = "0" * 64
    path.write_text(json.dumps(report))
    record.update(inventory_sha256=release.digest(path.read_bytes()))
    with pytest.raises(ValueError):
        assess(tmp_path, req, context, record)


def test_repeated_requirement_keys_are_rejected(tmp_path):
    req, context, record = example(tmp_path)
    path = tmp_path / req["source"]
    path.write_text(path.read_text().replace("  statement: Check", "  statement: Conflicting\n  statement: Check"))
    with pytest.raises(ValueError):
        assess(tmp_path, req, context, record)


@pytest.mark.parametrize("marker", ["RESULT: PASS/FAIL", "RESULT: PASS-with-errors", "RESULT: PASS\n- RESULT: FAIL"])
def test_historical_conflicting_markers_cannot_pass(index, monkeypatch, marker):
    evidence = ROOT / "infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md"
    text = evidence.read_text().replace("RESULT: PASS", marker)
    real = Path.read_text
    monkeypatch.setattr(Path, "read_text", lambda p, *a, **k: text if p == evidence else real(p, *a, **k))
    assert not release.evidence_for(HUB, index, ROOT_TF)[1]


def test_named_module_runs_are_included_once(manifest):
    rows = {row["id"]: row["tests"] for row in manifest["requirements"]}
    test = "infra/terraform/modules/networking/virtual-network/tests/baseline.tftest.hcl"
    for rid in ("VNET-STD-002", "VNET-STD-003", "VNET-STD-005"):
        assert rows[rid].count(test) == 1


def test_tags_bind_the_shared_guardrail_helpers(tmp_path):
    req, context, _ = example(tmp_path)
    policy = "infra/policy-as-code/opa/vnet/"
    for name in ["GR_001.rego", "GR_003.rego"]:
        (tmp_path / policy / name).write_text(name)
    req["policy_controls"] = [policy + "GR_003.rego"]
    assert policy + "GR_001.rego" in release.binding(tmp_path, req, context)["controls"]


@pytest.mark.parametrize("check", ["opa/vnet/HUB_STD_007.rego", "azure-policy/vnet/tag.json"])
def test_a_helper_or_definition_alone_cannot_be_the_executed_check(tmp_path, check):
    req, context, run = example(tmp_path)
    path = "infra/policy-as-code/" + check
    if path.endswith(".json"):
        (tmp_path / path).parent.mkdir(parents=True)
        (tmp_path / path).write_text("{}")
        req["policy_controls"].append(path)
        run.update(release.binding(tmp_path, req, context), tested_revision=save(tmp_path))
    with pytest.raises(ValueError, match="unbound"):
        assess(tmp_path, req, context, dict(run, check=path))


def test_history_cannot_read_files_outside_the_repository(index, monkeypatch, tmp_path):
    path = tmp_path / "outside.md"
    path.write_text("RESULT: PASS\n| HUB-STD-002 | passed |\n")
    with_proof(index, monkeypatch, HUB, evidence=str(path))
    with pytest.raises(ValueError, match="unsafe"):
        release.evidence_for(HUB, index, ROOT_TF)


@pytest.mark.parametrize("day", ["20261211", "2026-W50-5"])
def test_run_dates_must_be_calendar_dates_for_revision_comparison(tmp_path, day):
    req, context, record = example(tmp_path)
    with pytest.raises(ValueError):
        assess(tmp_path, req, context, dict(record, date=day))


def test_an_input_only_in_the_tested_tree_cannot_be_omitted(tmp_path):
    req, context, record = example(tmp_path)
    override = tmp_path / ROOT_TF / "override.tf"
    override.write_text("historical input")
    record["tested_revision"] = save(tmp_path)
    override.unlink()
    save(tmp_path)
    assert assess(tmp_path, req, context, record)["status"] == "stale"


@pytest.mark.parametrize("defect", ["missing", "mismatch", "module"])
def test_complete_inventory_cannot_contradict_its_contents(tmp_path, complete_example, defect):
    req, context, record = complete_example
    path = tmp_path / "inventory.json"
    report = json.loads(path.read_bytes())
    tf = report["terraform"]
    if defect == "missing":
        tf["roots"][0].pop("providers", None)
    elif defect == "mismatch":
        tf["roots"][0]["providers"] = [{"platforms": {"linux_amd64": "mismatch"}}]
    else:
        tf["modules"] = [{"path": "infra/terraform/modules/networking/virtual-network/main.tf",
                          "content": "mismatch", "nested": "unresolved"}]
    path.write_text(json.dumps(report))
    record.update(inventory_sha256=release.digest(path.read_bytes()))
    with pytest.raises(ValueError, match="inventory"):
        assess(tmp_path, req, context, record)


@pytest.mark.parametrize("result", ["skipped", "failed"])
def test_synthetic_live_non_pass_remains_visible(tmp_path, result):
    req, context, record = example(tmp_path)
    context.update(synthetic=True)
    record.update(scope="azure", result=result, check="readback", cases=0, observations={})
    assert assess(tmp_path, req, context, record)["status"] == result


@pytest.mark.parametrize("scope,kind", [("azure", "readback"), ("end_to_end", "traffic")])
def test_a_relabelled_run_needs_independent_live_observations(tmp_path, scope, kind):
    req, context, record = example(tmp_path)
    record.update(scope=scope, check=kind, observations={k: kind for k in req["applies_to"]})
    assert assess(tmp_path, req, context, record)["status"] == "unknown"


def test_a_report_cannot_assert_its_own_completeness(tmp_path, monkeypatch):
    req, context, record = example(tmp_path)
    fresh = json.loads((tmp_path / "inventory.json").read_bytes())
    fresh.update(status="incomplete", gaps=["unverified supplier"])
    monkeypatch.setattr(dependency_inventory, "build", lambda root: fresh)
    with pytest.raises(ValueError, match="inventory"):
        assess(tmp_path, req, context, record)


def test_live_observation_cannot_be_reused_for_a_different_receipt(tmp_path, complete_example):
    req, context, record = complete_example
    record.update(scope="azure", check="readback", observations=dict.fromkeys(req["applies_to"], "readback"))
    run = assess(tmp_path, req, context, record, observed=True)
    assert run["status"] == "passed"
    assert assess(tmp_path, req, dict(context, synthetic=True), record, observed=True)["status"] == "unknown"
    record.update(date="2026-12-12")
    receipt = tmp_path / "receipt.json"
    receipt.write_text(json.dumps(record))
    ref = {"evidence": receipt.name, "sha256": release.digest(receipt.read_bytes()), "observation": run["observation"]}
    with pytest.raises(ValueError, match="observation"):
        release.assess_run(tmp_path, req, context, ref, AS_OF)


def test_unrelated_inventory_changes_do_not_revoke_a_scoped_run(tmp_path, monkeypatch):
    req, context, record = example(tmp_path)
    other = Path("infra/terraform/modules/other/example/main.tf")
    (tmp_path / other).parent.mkdir(parents=True)
    (tmp_path / other).write_text("outside the release")
    save(tmp_path)
    report = json.loads((tmp_path / "inventory.json").read_bytes())

    def rebuild(root):
        assert (root / ROOT_TF / "main.tf").read_text() == "root"
        assert not (root / other).exists(), "verify the inventory at the tested commit"
        return report

    monkeypatch.setattr(dependency_inventory, "build", rebuild)
    assert assess(tmp_path, req, context, record)["status"] == "passed"


def test_design_checks_and_fixture_based_tests_include_their_inputs(tmp_path):
    req, context, _ = example(tmp_path)
    tests = "infra/policy-as-code/checkov/vnet/tests/"
    test = tests + "test_vnet.py"
    plans = {tests + f"fixtures/plan-avm-{outcome}.json" for outcome in ("pass", "fail")}
    schemas = {"scripts/check_overlay.py", "scripts/check_pattern_standards.py", "scripts/repo_docs.py",
               "schemas/architecture-model.schema.json", "schemas/organisation-overlay.schema.json"}
    for name in plans | schemas | {test}:
        (tmp_path / name).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / name).write_text(name)
    req.update(design_check="check tag values", proven_by=[test])
    scope = release.binding(tmp_path, req, context)
    assert plans <= scope["inputs"].keys()
    assert schemas <= scope["controls"].keys()


@pytest.mark.parametrize("action", ["add", "delete"])
def test_changed_terraform_input_set_is_stale(tmp_path, action):
    req, context, record = example(tmp_path)
    extra = tmp_path / ROOT_TF / "other.tf"
    extra.write_text("new")
    if action == "delete":
        record.update(release.binding(tmp_path, req, context), tested_revision=save(tmp_path))
        path = tmp_path / "inventory.json"
        data = json.loads(path.read_bytes())
        data["inputs"].update(record["dependencies"])
        path.write_bytes(dependency_inventory.canonical(data))
        record.update(inventory_sha256=release.digest(path.read_bytes()))
        extra.unlink()
    save(tmp_path)
    assert assess(tmp_path, req, context, record)["status"] == "stale"


def test_a_requirement_cannot_borrow_another_services_authentication_policy():
    policies = {name: {"GR-004": {"status": "partial", "requirements": [rid], "opa": name}}
                for name, rid in (("blob", "BLOB-STD-002"), ("events", "EH-STD-004"))}
    req = {"id": "BLOB-STD-002", "policy_controls": [], "proven_by": []}
    release.add_guardrails(req, {"checked_by": "GR-004"}, policies, {})
    assert req["policy_controls"] == ["blob"]
    global_req = {"id": "GR-004", "policy_controls": [], "proven_by": []}
    release.add_guardrails(global_req, {}, policies, {})
    assert global_req["policy_controls"] == ["blob", "events"]
