import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_traceability as check  # noqa: E402

MODULE = "infra/terraform/modules/x/y"
STANDARD = {
    "musts": [
        {"id": "X-STD-001", "must": "a", "set_by": MODULE},
        {"id": "X-STD-002", "must": "b", "set_by": None},
        {"id": "X-STD-003", "must": "c", "set_by": MODULE},
    ]
}
TESTS = 'run "X_STD_001_private" {\n}\nrun "X_STD_003_tls" {\n}\nrun "basic_rejected" {\n}\n'


def test_each_requirement_the_module_sets_has_a_named_test():
    assert check.untested(STANDARD, MODULE, TESTS) == []
    assert check.untested(STANDARD, MODULE, TESTS.replace("X_STD_003_tls", "tls")) == [
        "X-STD-003: set by this module, but no test run is named X_STD_003_..."
    ]


def test_a_run_that_only_expects_failure_does_not_prove_the_setting():
    tests = TESTS.replace('X_STD_003_tls" {\n}', 'X_STD_003_bad_rejected" {\n  expect_failures = [var.tls]\n}')
    assert check.untested(STANDARD, MODULE, tests) == [
        "X-STD-003: every run named X_STD_003_... expects a failure, "
        "so none shows the module sets it"
    ]


def test_a_named_test_in_a_proving_file_counts_when_the_module_cannot_expose_it():
    tests = TESTS.replace("X_STD_003_tls", "tls")
    proof = {"X-STD-003": "def test_x_std_003_plan_with_the_default_is_not_denied():\n"}
    assert check.untested(STANDARD, MODULE, tests, proof) == []
    assert check.untested(STANDARD, MODULE, tests, {"X-STD-003": "def test_other():\n"}) == [
        "X-STD-003: set by this module, but no test run is named X_STD_003_..."
    ]


def test_a_requirement_set_elsewhere_needs_no_test():
    assert "X-STD-002" not in " ".join(check.untested(STANDARD, MODULE, ""))


def test_code_may_cite_only_ids_that_exist():
    text = '# X-STD-001\nrun "X_STD_009_x" {}\nerror_message = "X-STD-008: no"'
    assert check.unknown(text, {"X-STD-001"}) == ["X-STD-008", "X-STD-009"]


def test_ids_never_disappear():
    old = {"musts": [{"id": "X-STD-001"}, {"id": "X-STD-002"}, {"id": "X-REQ-001"}]}
    new = {"musts": [{"id": "X-STD-001"}, {"id": "X-STD-003", "replaces": ["X-REQ-001"]}]}
    assert check.removed(old, new) == ["X-STD-002"]
    assert check.removed(old, None) == ["X-STD-001", "X-STD-002", "X-REQ-001"]


def test_rewording_only_flags_requirements_the_module_sets():
    reviewed = check.reviewed_wording(STANDARD, MODULE)
    reworded = {"musts": [{**STANDARD["musts"][0]}, {**STANDARD["musts"][1], "must": "z"}, STANDARD["musts"][2]]}
    assert check.module_stale(reworded, MODULE, reviewed) == []
    reworded["musts"][0]["must"] = "z"
    assert check.module_stale(reworded, MODULE, reviewed) == [
        "X-STD-001: new or reworded since this module was reviewed"
    ]


def test_a_traced_run_must_read_more_than_its_inputs():
    text = (
        'run "X_STD_001_private" {\n  command = apply\n  assert {\n'
        '    condition     = module.ns.resource.public == false\n    error_message = "X-STD-001: {off}"\n  }\n}\n'
        'run "X_STD_003_tls" {\n  assert {\n    condition = local.tls == "1.2"\n'
        '    error_message = "X-STD-003: tls"\n  }\n}\n'
        'run "X_STD_004_rejects" {\n  variables { sku = "Basic" }\n  expect_failures = [var.sku]\n}\n'
        'run "other" {\n  assert {\n    condition = var.x\n    error_message = "x"\n  }\n}\n'
    )
    assert check.input_only(text) == [
        "X-STD-003: test X_STD_003_tls checks only var. and local. values, not the planned resource"
    ]


PATTERN = "# P\n\n## Build it\n\n1. Create the alerts (X-STD-002).\n\n## Requirement inheritance\n\nX-STD-009\n\n## Run it\n\nNothing.\n"


def test_a_requirement_the_module_does_not_set_is_delivered_somewhere():
    standard = {"musts": [*STANDARD["musts"], {"id": "X-STD-009", "must": "d", "set_by": None}]}
    assert check.undelivered(standard, MODULE, PATTERN, "") == [
        "X-STD-009: the module does not set it, and neither the runbook nor the pattern's "
        "Build it or Run it steps cite it"
    ]
    assert check.undelivered(standard, MODULE, PATTERN, "Lift the lock (X-STD-009).") == []


def test_a_runbook_is_reviewed_again_when_a_requirement_it_cites_changes():
    runbook = "Check the alerts (X-STD-002)."
    reviewed = check.cited_wording(STANDARD, runbook)
    assert reviewed == {"X-STD-002": check.wording(STANDARD)["X-STD-002"]}
    changed = {"musts": [STANDARD["musts"][0], {**STANDARD["musts"][1], "must": "z"}, STANDARD["musts"][2]]}
    assert check.runbook_stale(changed, runbook, reviewed) == [
        "X-STD-002: new or reworded since this runbook was reviewed"
    ]


def test_controls_named_after_a_requirement_must_name_a_real_one():
    files = {
        "opa/eh/X_STD_001.rego": "package p\n# X-STD-001\n",
        "opa/eh/X_STD_001_test.rego": "package p\n",
        "opa/eh/X_STD_099.rego": "package p\n",
        "opa/eh/X_STD_002.rego": "package p\n",
    }
    assert check.control_problems(files, {"X-STD-001", "X-STD-002", "X-STD-099"}) == [
        "opa/eh/X_STD_002.rego: no X_STD_002_test.rego beside it",
        "opa/eh/X_STD_099.rego: no X_STD_099_test.rego beside it",
    ]
    assert check.control_problems(files, {"X-STD-001", "X-STD-002"})[-1] == (
        "opa/eh/X_STD_099.rego: X-STD-099 is in no standard"
    )


def test_a_module_with_tests_but_missing_steps_stays_pending(monkeypatch, capsys):
    """It was told to leave PENDING, then failed for the missing steps."""
    standard = {"musts": [{"id": "XX-STD-001", "must": "Do it.", "set_by": None}]}
    row = {"module": "m", "loaded": standard, "runbook": None}
    for name, value in {
        "PENDING": {"m"},
        "rows": lambda: iter([row]),
        "modules": lambda: iter([("m", standard)]),
        "read": lambda *_: "",
        "text": lambda _: "",
        "control_problems": lambda *_: [],
        "base_standards": dict,
    }.items():
        monkeypatch.setattr(check, name, value)
    monkeypatch.setattr(sys, "argv", ["check_traceability.py"])
    with pytest.raises(SystemExit) as done:
        check.main()
    assert done.value.code == 0
    assert "NOT CHECKED m: 1 problem(s), pending" in capsys.readouterr().out


def test_supporting_modules_prove_only_named_prerequisites():
    """Supporting code must trace to a real plan assertion without claiming a whole requirement."""
    from check_resource_coverage import supporting_modules

    register = check.load_yaml(check.ROOT / "architecture/resource-coverage.yaml")
    for row in register["resources"]:
        for module in supporting_modules(row):
            standard = check.load_yaml(check.ROOT / row["standard"])
            assert not check.sets(standard, module), "Use a primary module for set_by requirements"
            claims = [
                (req, path)
                for req in check.requirements(standard)
                for path in req.get("proven_by", [])
                if path.startswith(module + "/tests/") and path.endswith(".tftest.hcl")
            ]
            assert claims, f"{module} needs evidence for its part of the service"
            for req, path in claims:
                assert req.get("gap"), f"{req['id']} must describe the outstanding service check"
                tests = check.text(path)
                assert not check.input_only(tests)
                prefix = check.runs_name(req["id"]) + "_"
                assert any(
                    name.startswith(prefix) and "expect_failures" not in body and "command = plan" in body
                    for name, body in check.blocks(tests).items()
                ), f"{path} needs a positive plan assertion for {req['id']}"


@pytest.mark.skipif(not shutil.which("terraform"), reason="Private DNS input validation needs Terraform")
def test_private_dns_input_contract_without_provider():
    import check_private_dns_inputs

    assert check_private_dns_inputs.main() == 0
