import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

from checkov.common.models.enums import CheckResult

TESTS = Path(__file__).resolve().parent
CHECKS = TESTS.parent / "checks"
NSG_ID = "/subscriptions/example/resourceGroups/example/providers/Microsoft.Network/networkSecurityGroups/example"
RESERVED = ("GatewaySubnet", "AzureFirewallSubnet", "AzureFirewallManagementSubnet", "RouteServerSubnet")
TAGS = dict(cost_centre="shared", owner="team", environment="test", data_classification="internal")
VNET_TYPE = "Microsoft.Network/virtualNetworks@2024-07-01"
SUBNET_TYPE = "Microsoft.Network/virtualNetworks/subnets@2024-07-01"


def load(name):
    spec = importlib.util.spec_from_file_location(f"vnet_{name}", CHECKS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check


def scan(path, framework, check_id):
    """Run the Checkov CLI as an operator would; return {result: [resource, ...]}."""
    target = "-d" if path.is_dir() else "-f"
    process = subprocess.run(
        [sys.executable, "-m", "checkov.main", target, str(path), "--framework", framework,
         "--external-checks-dir", str(CHECKS), "--check", check_id, "--skip-download", "-o", "json"],
        capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    report = json.loads(process.stdout)
    results = report.get("results", {})
    return {key: sorted(item["resource"] for item in results.get(f"{key}_checks", [])) for key in ("passed", "failed")}


class VnetTagsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.check = load("GR_003_vnet_tags")

    def result(self, conf, entity=None):
        self.check.entity_type = entity or ("azapi_resource" if "type" in conf else "azurerm_virtual_network")
        return self.check.scan_resource_conf(conf)

    def test_compliant_and_invalid_tags(self):
        tags = TAGS
        for extra in ({}, {"type": [VNET_TYPE]}):
            self.assertEqual(self.result({**extra, "tags": [tags]}), CheckResult.PASSED)
            for key in tags:
                for value in ("", None, "${var.unknown}"):
                    with self.subTest(key=key, value=value, extra=extra):
                        self.assertEqual(self.result({**extra, "tags": [{**tags, key: value}]}), CheckResult.FAILED)
                self.assertEqual(self.result({**extra, "tags": [{k: v for k, v in tags.items() if k != key}]}), CheckResult.FAILED)
            for conf in ({}, {"tags": ["${var.tags}"]}, {"tags": [None]}):
                self.assertEqual(self.result({**extra, **conf}), CheckResult.FAILED)

    def test_whitespace_only_value_fails(self):
        for value in (" ", "\t\n", "true_after_unknown"):
            with self.subTest(value=value):
                self.assertEqual(self.result({"tags": [{**TAGS, "owner": value}]}), CheckResult.FAILED)

    def test_update_resource_tags_are_in_the_body(self):
        for body, expected in (({"tags": TAGS}, CheckResult.PASSED), ({"tags": None}, CheckResult.FAILED),
                               ({"tags": {"owner": "team"}}, CheckResult.FAILED), ({}, CheckResult.FAILED)):
            with self.subTest(body=body):
                conf = {"type": [VNET_TYPE], "body": [body]}
                self.assertEqual(self.result(conf, "azapi_update_resource"), expected)
        self.assertIn("azapi_update_resource", self.check.supported_resources)

    def test_other_azapi_types_are_not_evaluated(self):
        for kind in (SUBNET_TYPE, "Microsoft.Network/networkSecurityGroups@2024-07-01"):
            with self.subTest(kind=kind):
                self.assertEqual(self.result({"type": [kind]}), CheckResult.UNKNOWN)

    def test_unresolved_resource_type_fails(self):
        # Missing, marked and referenced types are all unknown at plan time.
        for kind in ("${var.type}", None, "true_after_unknown", "terraform_data.x.output"):
            with self.subTest(kind=kind):
                self.assertEqual(self.result({"type": [kind], "tags": [TAGS]}), CheckResult.FAILED)
        self.assertEqual(self.result({"tags": [TAGS]}, "azapi_resource"), CheckResult.FAILED)

    def test_azapi_type_match_ignores_case(self):
        self.assertEqual(self.result({"type": [VNET_TYPE.lower()]}), CheckResult.FAILED)

    def test_avm_plan_fixtures(self):
        passed = scan(TESTS / "fixtures/plan-avm-pass.json", "terraform_plan", "CKV_AAC_VNET_003")
        self.assertEqual((len(passed["passed"]), passed["failed"]), (1, []))
        failed = scan(TESTS / "fixtures/plan-avm-fail.json", "terraform_plan", "CKV_AAC_VNET_003")
        self.assertEqual((failed["passed"], len(failed["failed"])), ([], 1))


class VnetSubnetsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.check = load("GR_001_vnet_subnets")

    def subnet(self, name="app", **properties):
        base = {"networkSecurityGroup": {"id": NSG_ID}, "defaultOutboundAccess": False}
        return self.check.scan_resource_conf(
            {"type": [SUBNET_TYPE], "name": [name], "body": [{"properties": {**base, **properties}}]}
        )

    def test_compliant_subnet(self):
        self.assertEqual(self.subnet(), CheckResult.PASSED)

    def test_missing_nsg_fails(self):
        for value in (None, {"id": None}, {"id": ""}, {}):
            with self.subTest(value=value):
                self.assertEqual(self.subnet(networkSecurityGroup=value), CheckResult.FAILED)

    def test_nsg_without_a_visible_id_is_not_a_pass(self):
        # A plan hides an ID that is unknown until apply, so it looks like "{}".
        marked = {"__startline__": 1, "__endline__": 1}
        self.assertEqual(self.subnet(networkSecurityGroup=marked), CheckResult.UNKNOWN)
        self.assertEqual(self.subnet(networkSecurityGroup=marked, defaultOutboundAccess=True), CheckResult.FAILED)
        good = {"name": "a", "properties": {"networkSecurityGroup": marked, "defaultOutboundAccess": False}}
        bad = {"name": "b", "properties": {"defaultOutboundAccess": False}}
        for subnets, expected in (([good], CheckResult.UNKNOWN), ([good, bad], CheckResult.FAILED)):
            conf = {"type": [VNET_TYPE], "body": [{"properties": {"subnets": subnets}}]}
            self.assertEqual(self.check.scan_resource_conf(conf), expected)

    def test_unresolved_resource_type_fails(self):
        for kind in ("${var.type}", "Microsoft.Network/${var.kind}@2024-07-01",
                     None, "true_after_unknown", "terraform_data.x.output"):
            with self.subTest(kind=kind):
                self.assertEqual(self.check.scan_resource_conf({"type": [kind]}), CheckResult.FAILED)
        conf = {"type": ["Microsoft.Network/routeTables@${var.api}"]}
        self.assertEqual(self.check.scan_resource_conf(conf), CheckResult.UNKNOWN)

    def test_default_outbound_must_be_false(self):
        for value in (True, None, "${var.unknown}"):
            with self.subTest(value=value):
                self.assertEqual(self.subnet(defaultOutboundAccess=value), CheckResult.FAILED)

    def test_reserved_subnets_need_no_nsg_but_must_be_private(self):
        for name in RESERVED:
            with self.subTest(name=name):
                self.assertEqual(self.subnet(name, networkSecurityGroup=None), CheckResult.PASSED)
                self.assertEqual(self.subnet(name, defaultOutboundAccess=True), CheckResult.FAILED)
        self.assertEqual(self.subnet("AzureBastionSubnet", networkSecurityGroup=None), CheckResult.FAILED)
        self.assertEqual(self.subnet("gatewaysubnet", networkSecurityGroup=None), CheckResult.FAILED)

    def test_unresolved_body_fails(self):
        for body in (None, ["${var.body}"], [{}], [{"properties": "${merge(local.a)}"}]):
            with self.subTest(body=body):
                conf = {"type": [SUBNET_TYPE], "name": ["app"], "body": body}
                self.assertEqual(self.check.scan_resource_conf(conf), CheckResult.FAILED)

    def test_inline_subnets_on_vnet(self):
        good = {"name": "a", "properties": {"networkSecurityGroup": {"id": NSG_ID}, "defaultOutboundAccess": False}}
        bad = {"name": "b", "properties": {"defaultOutboundAccess": False}}

        def vnet(properties):
            return self.check.scan_resource_conf({"type": [VNET_TYPE], "body": [{"properties": properties}]})

        self.assertEqual(vnet({}), CheckResult.PASSED)
        self.assertEqual(vnet({"subnets": [good]}), CheckResult.PASSED)
        self.assertEqual(vnet({"subnets": [good, bad]}), CheckResult.FAILED)
        self.assertEqual(vnet({"subnets": "${var.subnets}"}), CheckResult.FAILED)

    def test_plan_without_visible_inline_subnets_is_not_a_pass(self):
        # A plan drops an unknown subnet list, so it looks the same as no list.
        for properties in ({}, {"subnets": [None]}, {"subnets": [[None]]}):
            with self.subTest(properties=properties):
                conf = {"type": [VNET_TYPE], "body": [{"properties": properties}], "__change_actions__": ["create"]}
                self.assertEqual(self.check.scan_resource_conf(conf), CheckResult.UNKNOWN)

    def test_unknown_marker_is_not_an_nsg_id(self):
        self.assertEqual(self.subnet(networkSecurityGroup={"id": "true_after_unknown"}), CheckResult.UNKNOWN)

    def test_update_resources(self):
        self.assertIn("azapi_update_resource", self.check.supported_resources)
        self.check.entity_type = "azapi_update_resource"
        self.addCleanup(setattr, self.check, "entity_type", "azapi_resource")
        for properties in ({"defaultOutboundAccess": True}, {"networkSecurityGroup": None}, {}):
            with self.subTest(properties=properties):
                self.assertEqual(self.check.scan_resource_conf(
                    {"type": [SUBNET_TYPE], "body": [{"properties": properties}]}), CheckResult.FAILED)
        for body in ({"tags": TAGS}, {"properties": {"enableVmProtection": True}}):
            with self.subTest(body=body):
                self.assertEqual(self.check.scan_resource_conf(
                    {"type": [VNET_TYPE], "body": [body]}), CheckResult.UNKNOWN)

    def test_other_types_are_not_evaluated(self):
        conf = {"type": ["Microsoft.Network/routeTables@2024-07-01"], "body": [{}]}
        self.assertEqual(self.check.scan_resource_conf(conf), CheckResult.UNKNOWN)

    def test_avm_plan_fixtures(self):
        passed = scan(TESTS / "fixtures/plan-avm-pass.json", "terraform_plan", "CKV_AAC_VNET_001")
        # Not counted as passes: the subnet whose NSG ID is unknown until apply,
        # and the VNet, whose plan shows no inline subnet list.
        self.assertEqual((len(passed["passed"]), passed["failed"]), (2, []))
        failed = scan(TESTS / "fixtures/plan-avm-fail.json", "terraform_plan", "CKV_AAC_VNET_001")
        self.assertEqual(len(failed["failed"]), 1)

    def test_source_fixtures(self):
        passed = scan(TESTS / "fixtures/azapi-pass", "terraform", "CKV_AAC_VNET_001")
        self.assertEqual((len(passed["passed"]), passed["failed"]), (2, []))
        failed = scan(TESTS / "fixtures/azapi-fail", "terraform", "CKV_AAC_VNET_001")
        self.assertEqual((failed["passed"], len(failed["failed"])), ([], 2))


if __name__ == "__main__":
    unittest.main()
