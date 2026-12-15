import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import unittest

from checkov.common.models.enums import CheckResult

TESTS = Path(__file__).resolve().parent
CHECKS = TESTS.parent / "checks"
OPA = TESTS.parents[2] / "opa" / "service-bus"
NAMESPACE = "azurerm_servicebus_namespace"
AVM = "module.service_bus.module.namespace.{}"
NAMESPACE_ADDRESS = AVM.format(NAMESPACE + ".this[0]")
NESTED_ADDRESS = AVM.format(NAMESPACE + ".nested[0]")
ENDPOINT_ADDRESS = AVM.format('azurerm_private_endpoint.this["namespace"]')
RULE_ADDRESSES = [AVM.format("azurerm_servicebus_namespace_authorization_rule.this"),
                  AVM.format("azurerm_servicebus_queue_authorization_rule.this"),
                  AVM.format("azurerm_servicebus_topic_authorization_rule.this")]
TAGS = dict(cost_centre="shared", owner="team", environment="test", data_classification="internal")


def load(name):
    spec = importlib.util.spec_from_file_location(f"eh_{name}", CHECKS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check


def scan(fixture, check_id, extra_env=None):
    """Run the Checkov CLI on a plan; return {result: [resource, ...]}."""
    process = subprocess.run(
        [sys.executable, "-m", "checkov.main", "-f", str(TESTS / "fixtures" / f"{fixture}.json"),
         "--framework", "terraform_plan", "--external-checks-dir", str(CHECKS), "--check", check_id,
         "--skip-download", "-o", "json"],
        capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **(extra_env or {})},
    )
    results = json.loads(process.stdout).get("results", {})
    return {key: sorted(item["resource"] for item in results.get(f"{key}_checks", [])) for key in ("passed", "failed")}


class PlanTest(unittest.TestCase):
    def assert_scan(self, fixture, check_id, passed, failed, env=None):
        self.assertEqual(scan(fixture, check_id, env), {"passed": sorted(passed), "failed": sorted(failed)})

    def assert_unknown_scan(self, check_id, passed, failed):
        # Checkov drops unknown values by default, or marks them when this variable is set.
        for env in ({"EVAL_TF_PLAN_AFTER_UNKNOWN": ""}, {"EVAL_TF_PLAN_AFTER_UNKNOWN": "true"}):
            with self.subTest(env=env):
                self.assert_scan("plan-unknown", check_id, passed, failed, env)

    def test_network(self):
        self.assert_scan("plan-pass", "CKV_AAC_SB_001", [NAMESPACE_ADDRESS], [])
        self.assert_scan("plan-fail", "CKV_AAC_SB_001", [], [NAMESPACE_ADDRESS])
        self.assert_unknown_scan("CKV_AAC_SB_001", [NESTED_ADDRESS], [NAMESPACE_ADDRESS])

    def test_encryption_and_authentication(self):
        self.assert_scan("plan-pass", "CKV_AAC_SB_002", [NAMESPACE_ADDRESS], [])
        self.assert_scan("plan-fail", "CKV_AAC_SB_002", [], [NAMESPACE_ADDRESS, *RULE_ADDRESSES])
        self.assert_unknown_scan("CKV_AAC_SB_002", [NESTED_ADDRESS], [NAMESPACE_ADDRESS])

    def test_tags(self):
        self.assert_scan("plan-pass", "CKV_AAC_SB_003", [NAMESPACE_ADDRESS, ENDPOINT_ADDRESS], [])
        self.assert_scan("plan-fail", "CKV_AAC_SB_003", [], [NAMESPACE_ADDRESS, ENDPOINT_ADDRESS])
        self.assert_unknown_scan("CKV_AAC_SB_003", [NESTED_ADDRESS], [NAMESPACE_ADDRESS, ENDPOINT_ADDRESS])


@unittest.skipUnless(os.environ.get("OPA") or shutil.which("opa"), "opa not available")
class OpaPlanTest(unittest.TestCase):
    def denials(self, fixture):
        process = subprocess.run(
            [os.environ.get("OPA", "opa"), "eval", "--format=json", "--input", str(TESTS / "fixtures" / f"{fixture}.json"),
             "--data", str(OPA), "data.servicebus.guardrails.deny"], capture_output=True, text=True, check=True)
        return sorted(m.split()[0] for m in json.loads(process.stdout)["result"][0]["expressions"][0]["value"])

    def test_plans(self):
        # This fixture passes the Checkov guardrails, but the namespace has no matching lock.
        self.assertEqual(self.denials("plan-pass"), ["SB-STD-010"])
        self.assertEqual(self.denials("plan-fail"), ["GR-001"] * 2 + ["GR-002"] * 5 + ["GR-003"] * 8 + ["GR-004"] + ["SB-STD-010"])
        self.assertEqual(self.denials("plan-unknown"), ["GR-001"] * 3 + ["GR-002"] * 2 + ["GR-003"] * 8 + ["GR-004"] + ["SB-STD-010"] * 2)


class UnitTest(unittest.TestCase):
    def test_network_values_must_be_explicit(self):
        check = load("GR_001_service_bus_network")
        rules = {"default_action": ["Allow"], "public_network_access_enabled": [False]}
        good = {"public_network_access_enabled": [False], "network_rule_set": [rules]}
        self.assertEqual(check.scan_resource_conf(good), CheckResult.PASSED)
        deny = {**rules, "default_action": ["Deny"]}
        self.assertEqual(check.scan_resource_conf({**good, "network_rule_set": [deny]}), CheckResult.PASSED)
        bad = [{"public_network_access_enabled": value} for value in ([True], [0], ["${var.x}"], ["a.b.c"])]
        bad += [{"network_rule_set": value} for value in (
            [{**rules, "public_network_access_enabled": [True]}], [{**deny, "public_network_access_enabled": [True]}],
            [{"default_action": ["Deny"]}], [rules, rules], ["true_after_unknown"], [])]
        for override in bad:
            with self.subTest(override=override):
                self.assertEqual(check.scan_resource_conf({**good, **override}), CheckResult.FAILED)
        self.assertEqual(check.scan_resource_conf({}), CheckResult.FAILED)

    def test_tls_local_authentication_and_shared_access_rules(self):
        check = load("GR_002_service_bus_tls")
        check.entity_type = NAMESPACE
        good = {"minimum_tls_version": ["1.2"], "local_auth_enabled": [False]}
        self.assertEqual(check.scan_resource_conf(good), CheckResult.PASSED)
        self.assertEqual(check.scan_resource_conf({**good, "minimum_tls_version": ["1.3"]}), CheckResult.PASSED)
        for key, value in (("minimum_tls_version", ["1.1"]), ("minimum_tls_version", ["${var.x}"]),
                           ("minimum_tls_version", None), ("local_auth_enabled", [True]),
                           ("local_auth_enabled", None)):
            with self.subTest(key=key, value=value):
                conf = {k: v for k, v in {**good, key: value}.items() if v is not None}
                self.assertEqual(check.scan_resource_conf(conf), CheckResult.FAILED)
        for check.entity_type in ("azurerm_servicebus_namespace_authorization_rule", "azurerm_servicebus_queue_authorization_rule",
                                  "azurerm_servicebus_topic_authorization_rule"):
            self.assertEqual(check.scan_resource_conf(good), CheckResult.FAILED)

    def test_tags_and_private_endpoint_selection(self):
        check = load("GR_003_service_bus_tags")
        check.entity_type = NAMESPACE
        self.assertEqual(check.scan_resource_conf({"tags": [TAGS]}), CheckResult.PASSED)
        for value in ("", " \t", None, "${var.owner}", "true_after_unknown"):
            with self.subTest(value=value):
                self.assertEqual(check.scan_resource_conf({"tags": [{**TAGS, "owner": value}]}), CheckResult.FAILED)
        self.assertEqual(check.scan_resource_conf({}), CheckResult.FAILED)
        check.entity_type = "azurerm_private_endpoint"
        connection = lambda **kw: {"private_service_connection": [kw]}
        self.assertEqual(check.scan_resource_conf(connection(subresource_names=[["registry"]])), CheckResult.UNKNOWN)
        # Unresolved or hidden target: it could be Service Bus, so require tags.
        for conf in (connection(subresource_names=[["namespace"]]), connection(subresource_names=["${var.x}"]),
                     connection(subresource_names=["true_after_unknown"]), connection(name=["pse"]),
                     {"private_service_connection": ["${var.x}"]}, {}):
            with self.subTest(conf=conf):
                self.assertEqual(check.scan_resource_conf(conf), CheckResult.FAILED)


if __name__ == "__main__":
    unittest.main()
