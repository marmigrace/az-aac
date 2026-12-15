"""Compare actual engine results on one synthetic snapshot. Azure checks are structural only."""

import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

from test_scan_plan import ADDRESS, FIXTURE, IDS, ROOT, plan, scanner


PUBLIC = "public_network_access_enabled"
ADMIN = "admin_enabled"
PULL = "anonymous_pull_enabled"
# Direct raw-engine probes include inputs the mandatory scanner must reject.
CASES = {
    "safe": (None, set()),
    "public": (PUBLIC, {"GR-001"}),
    "admin": (ADMIN, {"GR-002", "ACR-STD-004"}),
    "anonymous": (PULL, {"ACR-STD-005"}),
    "missing_public": (PUBLIC, {"GR-001"}),
    "missing_admin": (ADMIN, {"GR-002", "ACR-STD-004"}),
    "missing_pull": (PULL, {"ACR-STD-005"}),
    "unknown": (PULL, set()),
    "wrong_provider": (None, set()),
    # The overlay exception is separate from engine findings, even while current.
    "excepted": (PULL, {"ACR-STD-005"}),
    "expired": (PULL, {"ACR-STD-005"}),
}


def case(name, field):
    data = plan()
    resource = data["planned_values"]["root_module"]["resources"][0]
    change = data["resource_changes"][0]
    configuration = data["configuration"]["root_module"]["resources"][0]
    for item in (resource, change, configuration):
        item.update(name=name, address=f"azurerm_container_registry.{name}")
    if name == "wrong_provider":
        resource["provider_name"] = change["provider_name"] = "registry.terraform.io/azure/azapi"
    elif name == "unknown":
        # Deliberately contradict the safe-looking values in the two views.
        change["change"]["after_unknown"][field] = True
    elif field:
        for values in (resource["values"], change["change"]["after"]):
            if name.startswith("missing"):
                del values[field]
            else:
                values[field] = True
    return data


def combine(plans):
    data = plans[0]
    for other in plans[1:]:
        for view in ("planned_values", "configuration"):
            data[view]["root_module"]["resources"].extend(other[view]["root_module"]["resources"])
        data["resource_changes"].extend(other["resource_changes"])
    return data


class PolicyComparison(unittest.TestCase):
    def test_inventory_and_unknowns_before_engine_credit(self):
        for name, (field, _) in CASES.items():
            data = case(name, field)
            address = data["resource_changes"][0]["address"]
            with self.subTest(name=name):
                if name.startswith("missing") or name in ("unknown", "wrong_provider"):
                    with self.assertRaises(scanner.ScanError):
                        scanner.validate_plan(data, [address])
                else:
                    scanner.validate_plan(data, [address])
        for inventory in ([], [ADDRESS, "azurerm_container_registry.unseen"]):
            with self.assertRaises(scanner.ScanError):
                scanner.validate_plan(plan(), inventory)

    @unittest.skipUnless(shutil.which("opa") and shutil.which("checkov"), "needs OPA and Checkov")
    def test_real_engines_agree_for_every_rule_and_address(self):
        scanner.scan(FIXTURE, [ADDRESS], "checkov", "opa")
        data = combine([case(name, field) for name, (field, _) in CASES.items()])
        expected = sorted(
            (f"azurerm_container_registry.{name}", rule, rule not in failed)
            for name, (_, failed) in CASES.items() for rule in IDS.values()
        )
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "plan.json"
            path.write_text(json.dumps(data), encoding="utf-8")
            # A real Checkov failure must not prevent inspection of OPA's findings.
            checkov = subprocess.run(scanner.checkov_command(path, "checkov"), capture_output=True, check=False)
            opa = scanner.opa_decision(scanner.run_tool(scanner.opa_command(path, "opa")))
        self.assertEqual(checkov.returncode, 1)
        report = scanner.parse_plan(checkov.stdout)
        self.assertEqual(report["summary"]["parsing_errors"], 0)
        self.assertEqual(report["results"]["skipped_checks"], [])
        checks = sorted(
            (row["resource"], IDS[row["check_id"]], row["check_result"]["result"] == "PASSED")
            for group in ("passed_checks", "failed_checks") for row in report["results"][group]
        )
        evaluations = sorted((r["address"], r["id"], r["passed"]) for r in opa["evaluations"])
        self.assertEqual(checks, expected)
        self.assertEqual(evaluations, expected)
        self.assertCountEqual([msg.split(":", 1)[0] for msg in opa["deny"]],
                              [f"{rule} {address}" for address, rule, passed in expected if not passed])

    def test_azure_predicates_against_pinned_microsoft_conditions(self):
        # Selected fields at the Azure/azure-policy revision in acr-handover.md.
        # This compares expressions, never the service's missing-value semantics.
        resource = "Microsoft.ContainerRegistry/registries"
        for scope, file, alias, builtin, intended in [
            ("azure-policy", "GR-001-acr-public-access", "publicNetworkAccess",
             {"notEquals": "Disabled"}, {"notEquals": "Disabled"}),
            ("azure-policy", "GR-002-acr-admin", "adminUserEnabled", {"equals": True}, {"notEquals": False}),
            ("azure-policy-requirements", "ACR-STD-004-admin", "adminUserEnabled",
             {"equals": True}, {"notEquals": False}),
            ("azure-policy-requirements", "ACR-STD-005-anonymous-pull", "anonymousPullEnabled",
             {"equals": True}, {"notEquals": False}),
        ]:
            with self.subTest(file=file):
                props = scanner.parse_plan((ROOT / scope / "acr" / f"{file}.json").read_bytes())["properties"]
                self.assertEqual(props["mode"], "Indexed")
                predicate = {"field": f"{resource}/{alias}", **intended}
                actual = props["policyRule"]
                self.assertEqual(actual["if"], {"allOf": [{"field": "type", "equals": resource}, predicate]})
                self.assertIs(type(actual["if"]["allOf"][1]["notEquals"]), type(intended["notEquals"]))
                self.assertEqual(predicate == {"field": predicate["field"], **builtin}, alias == "publicNetworkAccess")
                if scope == "azure-policy":
                    self.assertEqual(props["parameters"]["effect"]["defaultValue"], "Audit")
                    self.assertEqual(actual["then"], {"effect": "[parameters('effect')]"})
                else:
                    self.assertEqual(actual["then"], {"effect": "Audit"})
