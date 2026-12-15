import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("scan_plan", ROOT / "acr" / "scan_plan.py")
scanner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scanner)
FIXTURE = ROOT / "checkov" / "tests" / "fixtures" / "plan-pass.json"
ADDRESS = "azurerm_container_registry.example"


def plan():
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def nested_plan():
    data = plan()
    address = 'module.outer["a.module.b"].module.inner[0].' + ADDRESS
    resource = data["planned_values"]["root_module"].pop("resources")[0]
    resource["address"] = address
    data["planned_values"]["root_module"]["child_modules"] = [{
        "address": 'module.outer["a.module.b"]',
        "child_modules": [{"address": 'module.outer["a.module.b"].module.inner[0]', "resources": [resource]}],
    }]
    data["resource_changes"][0]["address"] = address
    return data, address


IDS = {
    "CKV_AAC_ACR_001": "GR-001",
    "CKV_AAC_ACR_002": "GR-002",
    "CKV_AAC_ACR_003": "GR-003",
    "CKV_AAC_ACR_STD_004": "ACR-STD-004",
    "CKV_AAC_ACR_STD_005": "ACR-STD-005",
}


def checkov_report(*addresses):
    rows = [
        {"resource": address, "check_id": check, "check_result": {"result": "PASSED"}}
        for address in addresses or [ADDRESS] for check in IDS
    ]
    return {
        "check_type": "terraform_plan",
        "summary": {"parsing_errors": 0, "passed": len(rows), "failed": 0, "skipped": 0},
        "results": {"parsing_errors": [], "passed_checks": rows, "failed_checks": [], "skipped_checks": []},
    }


def opa_report(*addresses):
    rows = [
        {"address": address, "id": check, "passed": True}
        for address in addresses or [ADDRESS] for check in IDS.values()
    ]
    return {"result": [{"expressions": [{"value": {"deny": [], "evaluations": rows}}]}]}


class PlanValidationTest(unittest.TestCase):
    def test_azapi_registry_beside_expected_registry_rejected(self):
        def with_azapi(kind, values):
            data = plan()
            data["planned_values"]["root_module"]["resources"].append(
                {"address": f"{kind}.x", "mode": "managed", "type": kind, "name": "x",
                 "provider_name": "registry.terraform.io/azure/azapi", "values": values})
            return data

        registry = "Microsoft.ContainerRegistry/registries@2025-04-01"
        for kind in ("azapi_resource", "azapi_update_resource"):
            for values in ({"type": registry}, {"type": registry.lower()}, {}, {"type": " "}, {"type": "${var.type}"}):
                with self.subTest(kind=kind, values=values), self.assertRaises(scanner.ScanError):
                    scanner.validate_plan(with_azapi(kind, values), [ADDRESS])
        scanner.validate_plan(with_azapi("azapi_resource", {
            "type": "Microsoft.ContainerRegistry/registries/replications@2025-04-01"}), [ADDRESS])

    def test_azapi_registry_cannot_hide_in_changes_alongside_safe_registry(self):
        registry = {"type": "Microsoft.ContainerRegistry/registries@2025-04-01"}
        other = {"type": "Microsoft.KeyVault/vaults@2024-01-01"}
        for action, before, after, unknown in [
            ("create", None, registry, {}),
            ("delete", registry, None, {}),
            ("update", registry, other, {}),
            ("create", None, other, {"type": True}),
            ("create", None, {}, {}),
            ("create", None, {"type": ""}, {}),
        ]:
            data = plan()
            data["resource_changes"].append({
                "address": "azapi_resource.other", "name": "other", "type": "azapi_resource",
                "provider_name": "registry.terraform.io/azure/azapi", "mode": "managed",
                "change": {"actions": [action], "before": before, "after": after, "after_unknown": unknown},
            })
            with self.subTest(action=action, after=after), self.assertRaises(scanner.ScanError):
                scanner.validate_plan(data, [ADDRESS])
        data["resource_changes"][-1]["change"]["after"] = other
        scanner.validate_plan(data, [ADDRESS])

    def test_compliant_and_nested_instances(self):
        scanner.validate_plan(plan(), [ADDRESS])
        nested, address = nested_plan()
        scanner.validate_plan(nested, [address])

    def test_exact_multiple_registry_inventory(self):
        data = plan()
        second = "azurerm_container_registry.other"
        resource = copy.deepcopy(data["planned_values"]["root_module"]["resources"][0])
        resource.update(address=second, name="other")
        data["planned_values"]["root_module"]["resources"].append(resource)
        change = copy.deepcopy(data["resource_changes"][0])
        change.update(address=second, name="other")
        data["resource_changes"].append(change)
        scanner.validate_plan(data, [ADDRESS, second])
        with self.assertRaises(scanner.ScanError):
            scanner.validate_plan(data, [ADDRESS])

    def test_real_terraform_show_shape_without_acr_rejected(self):
        # Captured from Terraform 1.10.5 show -json of a local terraform_data plan.
        fixture = Path(__file__).parent / "fixtures" / "terraform-data-show.json"
        with self.assertRaises(scanner.ScanError):
            scanner.validate_plan(json.loads(fixture.read_text()), [ADDRESS])

    def test_bad_json_rejected(self):
        for data in (b"", b"{", b'{"a": 1, "a": 2}', b'{"a": NaN}', b"\xff"):
            with self.subTest(data=data), self.assertRaises(scanner.ScanError):
                scanner.parse_plan(data)

    def test_invalid_inventory_rejected(self):
        for expected in ([], [ADDRESS, ADDRESS], ["other"], [ADDRESS + " "], ["azurerm_container_registry."]):
            with self.subTest(expected=expected), self.assertRaises(scanner.ScanError):
                scanner.validate_plan(plan(), expected)

    def test_missing_invalid_or_incomplete_plan_rejected(self):
        for data in (
            {}, [], {"format_version": "1.2"},
            {**plan(), "complete": False},
            {**plan(), "complete": None},
            {**plan(), "errored": True},
            {**plan(), "format_version": "1.1"},
            {**plan(), "deferred_changes": [{}]},
            {**plan(), "resource_changes": None},
            {**plan(), "configuration": {}},
        ):
            with self.subTest(data=data), self.assertRaises(scanner.ScanError):
                scanner.validate_plan(data, [ADDRESS])

    def test_missing_extra_duplicate_or_mismatched_address_rejected(self):
        mutations = []
        data = plan()
        data["planned_values"]["root_module"]["resources"] = []
        mutations.append(data)
        data = plan()
        data["planned_values"]["root_module"]["resources"].append(copy.deepcopy(data["planned_values"]["root_module"]["resources"][0]))
        mutations.append(data)
        data = plan()
        data["planned_values"]["root_module"]["resources"][0]["address"] = "azurerm_container_registry.other"
        mutations.append(data)
        data = plan()
        data["resource_changes"][0]["address"] = "azurerm_container_registry.other"
        mutations.append(data)
        data = plan()
        data["resource_changes"].append(copy.deepcopy(data["resource_changes"][0]))
        mutations.append(data)
        data = plan()
        data["resource_changes"] = []
        mutations.append(data)
        data = plan()
        del data["planned_values"]["root_module"]["resources"][0]["type"]
        mutations.append(data)
        data = plan()
        data["resource_changes"][0]["type"] = None
        mutations.append(data)
        data = plan()
        extra = copy.deepcopy(data["planned_values"]["root_module"]["resources"][0])
        extra["address"] = "azurerm_container_registry.other"
        extra["name"] = "other"
        data["planned_values"]["root_module"]["resources"].append(extra)
        mutations.append(data)
        for data in mutations:
            with self.subTest(data=data), self.assertRaises(scanner.ScanError):
                scanner.validate_plan(data, [ADDRESS])

    def test_malformed_module_arrays_rejected(self):
        for field in ("resources", "child_modules"):
            for value in (None, {}, "invalid"):
                data = plan()
                data["planned_values"]["root_module"][field] = value
                with self.subTest(field=field, value=value), self.assertRaises(scanner.ScanError):
                    scanner.validate_plan(data, [ADDRESS])
        data, address = nested_plan()
        data["planned_values"]["root_module"]["child_modules"][0]["child_modules"] = {}
        with self.assertRaises(scanner.ScanError):
            scanner.validate_plan(data, [address])

    def test_each_policy_flag_is_explicit_known_boolean_in_both_views(self):
        for field in ("public_network_access_enabled", "admin_enabled", "anonymous_pull_enabled"):
            for case in ("missing", "unknown", "mismatch", "null", "integer", "string"):
                data = plan()
                values = data["planned_values"]["root_module"]["resources"][0]["values"]
                change = data["resource_changes"][0]["change"]
                after = change["after"]
                if case == "missing":
                    values.pop(field, None)
                    after.pop(field, None)
                elif case == "unknown":
                    change["after_unknown"][field] = True
                elif case == "mismatch":
                    after[field] = True
                else:
                    after[field] = values[field] = {"integer": 0, "string": "false", "null": None}[case]
                with self.subTest(field=field, case=case), self.assertRaises(scanner.ScanError):
                    scanner.validate_plan(data, [ADDRESS])

    def test_bad_acr_changes_rejected(self):
        changes = [
            ("actions", ["delete"]),
            ("after", None),
            ("after_unknown", {"admin_enabled": True}),
            ("after_unknown", {"tags": {"owner": True}}),
            ("after_unknown", {"tags": True}),
            ("after_unknown", None),
        ]
        for key, value in changes:
            data = plan()
            data["resource_changes"][0]["change"][key] = value
            with self.subTest(key=key, value=value), self.assertRaises(scanner.ScanError):
                scanner.validate_plan(data, [ADDRESS])
        data = plan()
        data["resource_changes"][0]["change"]["after"]["admin_enabled"] = True
        with self.assertRaises(scanner.ScanError):
            scanner.validate_plan(data, [ADDRESS])
        data = plan()
        data["resource_changes"][0]["name"] = "other"
        with self.assertRaises(scanner.ScanError):
            scanner.validate_plan(data, [ADDRESS])

    def test_noop_plan_and_noncompliant_values_reach_scanners(self):
        data = plan()
        data["applyable"] = False
        data["resource_changes"][0]["change"]["actions"] = ["no-op"]
        scanner.validate_plan(data, [ADDRESS])
        for value in (data["planned_values"]["root_module"]["resources"][0]["values"], data["resource_changes"][0]["change"]["after"]):
            value["admin_enabled"] = True
        scanner.validate_plan(data, [ADDRESS])

    def test_whitespace_tags_reach_policy_engines_unchanged(self):
        data = plan()
        for value in (data["planned_values"]["root_module"]["resources"][0]["values"], data["resource_changes"][0]["change"]["after"]):
            value["tags"]["owner"] = " \t\u00a0"
        def deny_snapshot(snapshot, expected, checkov, opa):
            copied = scanner.parse_plan(snapshot.read_bytes())
            self.assertEqual(copied["planned_values"]["root_module"]["resources"][0]["values"]["tags"]["owner"], " \t\u00a0")
            self.assertEqual(copied["resource_changes"][0]["change"]["after"]["tags"]["owner"], " \t\u00a0")
            raise scanner.ScanError("policy denial")

        with patch.object(sys, "argv", ["scan_plan.py", "mock.tfplan", "--expected", ADDRESS]), \
                patch.object(scanner, "show_plan", return_value=json.dumps(data).encode()), \
                patch.object(scanner, "scan", side_effect=deny_snapshot) as scan:
            self.assertEqual(scanner.main(), 1)
            self.assertEqual(scan.call_count, 1)


class ScannerTest(unittest.TestCase):
    def test_show_must_succeed_before_json_can_be_used(self):
        with patch.object(scanner.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, stdout=b"{}")) as run:
            self.assertEqual(scanner.show_plan("terraform", Path("test.tfplan")), b"{}")
            self.assertEqual(run.call_args.args[0], ["terraform", "show", "-json", "test.tfplan"])
        with patch.object(scanner.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, stdout=b"{}")):
            with self.assertRaises(scanner.ScanError):
                scanner.show_plan("terraform", Path("test.tfplan"))
        with patch.object(scanner.subprocess, "run", side_effect=FileNotFoundError):
            with self.assertRaises(scanner.ScanError):
                scanner.show_plan("terraform", Path("test.tfplan"))

    def test_validation_precedes_both_engines(self):
        argv = ["scan_plan.py", "mock.tfplan", "--expected", ADDRESS]
        with patch.object(sys, "argv", argv), patch.object(scanner, "show_plan", return_value=b"{}"), patch.object(scanner, "scan") as scan:
            self.assertEqual(scanner.main(), 1)
            scan.assert_not_called()
        data = FIXTURE.read_bytes()
        with patch.object(sys, "argv", argv), patch.object(scanner, "show_plan", return_value=data), patch.object(scanner, "scan") as scan:
            def verify_snapshot(snapshot, expected, checkov, opa):
                self.assertEqual(snapshot.read_bytes(), data)
                self.assertEqual(expected, [ADDRESS])

            scan.side_effect = verify_snapshot
            self.assertEqual(scanner.main(), 0)
            self.assertEqual(scan.call_count, 1)

    def test_absent_registry_inventory_stops_before_engines(self):
        unrelated = Path(__file__).parent / "fixtures" / "terraform-data-show.json"
        no_resources = plan()
        no_resources["planned_values"]["root_module"]["resources"] = []
        malformed = plan()
        malformed["planned_values"]["root_module"]["resources"] = None
        for data in ({}, no_resources, malformed, json.loads(unrelated.read_text())):
            with self.subTest(data=data), \
                    patch.object(sys, "argv", ["scan_plan.py", "mock.tfplan", "--expected", ADDRESS]), \
                    patch.object(scanner, "show_plan", return_value=json.dumps(data).encode()), \
                    patch.object(scanner, "scan") as scan:
                self.assertEqual(scanner.main(), 1)
                scan.assert_not_called()

    def test_both_engines_must_pass(self):
        with patch.object(scanner, "run_tool", side_effect=[checkov_report(), opa_report()]) as run:
            scanner.scan(Path("plan.json"), [ADDRESS], "checkov", "opa")
            self.assertEqual(run.call_count, 2)

    def test_exact_evidence_per_target_from_each_engine(self):
        addresses = [ADDRESS, "azurerm_container_registry.second"]
        with patch.object(scanner, "run_tool", side_effect=[checkov_report(*addresses), opa_report(*addresses)]) as run:
            scanner.scan(Path("plan.json"), addresses, "checkov", "opa")
            self.assertIn(",".join(sorted(IDS)), run.call_args_list[0].args[0])
            self.assertEqual(run.call_args_list[1].args[0][-1], "data.acr.guardrails.decision")
        for engine in ("opa", "checkov"):
            for case in ("missing", "duplicate", "wrong_id", "other_address", "failed", "error"):
                checkov = checkov_report(*addresses)
                opa = opa_report(*addresses)
                if engine == "opa":
                    rows = opa["result"][0]["expressions"][0]["value"]["evaluations"]
                    if case == "failed":
                        rows[-1]["passed"] = 1
                    if case == "error":
                        opa["errors"] = [{"message": "partial evaluation"}]
                else:
                    rows = checkov["results"]["passed_checks"]
                    if case == "failed":
                        rows[-1]["check_result"]["result"] = "FAILED"
                    if case == "error":
                        checkov["summary"]["skipped"] = 1
                if case == "missing":
                    rows.pop()
                if case == "duplicate":
                    rows[-1] = rows[-2]
                if case == "wrong_id":
                    rows[-1]["id" if engine == "opa" else "check_id"] = "unrelated"
                if case == "other_address":
                    rows[-1]["address" if engine == "opa" else "resource"] = ADDRESS
                with self.subTest(engine=engine, case=case), patch.object(scanner, "run_tool", side_effect=[checkov, opa]):
                    with self.assertRaises(scanner.ScanError):
                        scanner.scan(Path("plan.json"), addresses, "checkov", "opa")

    def test_opa_requires_one_complete_decision_even_with_no_denials(self):
        result = opa_report()["result"][0]
        expression = result["expressions"][0]
        denied = opa_report()
        denied["result"][0]["expressions"][0]["value"]["deny"] = ["GR-001 failure"]
        for report in (
            {"result": [{"expressions": [{"value": []}]}]},
            {"result": [result, result]},
            {"result": [{"expressions": [expression, expression]}]},
            {"result": [{"expressions": [{"value": {"deny": [], "evaluations": []}}]}]},
            denied,
        ):
            with self.subTest(report=report), patch.object(scanner, "run_tool", side_effect=[checkov_report(), report]):
                with self.assertRaises(scanner.ScanError):
                    scanner.scan(Path("plan.json"), [ADDRESS], "checkov", "opa")

    def test_empty_missing_skipped_or_failed_checkov_rejected(self):
        reports = [
            {},
            {**checkov_report(), "check_type": "terraform"},
            {**checkov_report(), "results": {**checkov_report()["results"], "parsing_errors": ["missing file"]}},
            {**checkov_report(), "results": {"passed_checks": [], "failed_checks": [], "skipped_checks": []}},
            {**checkov_report(), "results": {**checkov_report()["results"], "skipped_checks": [{}]}},
            {**checkov_report(), "results": {**checkov_report()["results"], "failed_checks": [{}]}},
        ]
        for report in reports:
            with self.subTest(report=report), patch.object(scanner, "run_tool", return_value=report) as run:
                with self.assertRaises(scanner.ScanError):
                    scanner.scan(Path("plan.json"), [ADDRESS], "checkov", "opa")
                self.assertEqual(run.call_count, 1)

    def test_missing_or_denying_opa_result_rejected(self):
        for report in ({}, {"result": []}, {"result": [{"expressions": [{"value": ["GR-001 failure"]}]}]}):
            with self.subTest(report=report), patch.object(scanner, "run_tool", side_effect=[checkov_report(), report]):
                with self.assertRaises(scanner.ScanError):
                    scanner.scan(Path("plan.json"), [ADDRESS], "checkov", "opa")


if __name__ == "__main__":
    unittest.main()
