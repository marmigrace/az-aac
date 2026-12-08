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
OPA = TESTS.parents[2] / "opa" / "postgresql"
SERVER = "azurerm_postgresql_flexible_server"
ADDRESS = "module.postgresql.module.server.{}"
SERVER_ADDRESS = ADDRESS.format(SERVER + ".this")
ENDPOINT_ADDRESS = ADDRESS.format('azurerm_private_endpoint.this_managed_dns_zone_groups["server"]')
RST_ADDRESS = ADDRESS.format(SERVER + '_configuration.this["require_secure_transport"]')
TLS_ADDRESS = ADDRESS.format(SERVER + '_configuration.this["ssl_min_protocol_version"]')
RULE_ADDRESS = ADDRESS.format(SERVER + '_firewall_rule.this["all"]')
TAGS = dict(cost_centre="shared", owner="team", environment="test", data_classification="internal")


def load(name):
    spec = importlib.util.spec_from_file_location(f"pg_{name}", CHECKS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check


def scan(fixture, check_id):
    """Run the Checkov CLI on a plan; return {result: [resource, ...]}."""
    process = subprocess.run(
        [sys.executable, "-m", "checkov.main", "-f", str(TESTS / "fixtures" / f"{fixture}.json"),
         "--framework", "terraform_plan", "--external-checks-dir", str(CHECKS), "--check", check_id,
         "--skip-download", "-o", "json"],
        capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    results = json.loads(process.stdout).get("results", {})
    return {key: sorted(item["resource"] for item in results.get(f"{key}_checks", [])) for key in ("passed", "failed")}


class PlanTest(unittest.TestCase):
    def assert_scan(self, fixture, check_id, passed, failed):
        self.assertEqual(scan(fixture, check_id), {"passed": sorted(passed), "failed": sorted(failed)})

    def test_network(self):
        self.assert_scan("plan-pass", "CKV_AAC_PG_001", [SERVER_ADDRESS], [])
        self.assert_scan("plan-fail", "CKV_AAC_PG_001", [], [SERVER_ADDRESS, RULE_ADDRESS])
        self.assert_scan("plan-unknown", "CKV_AAC_PG_001", [], [SERVER_ADDRESS])

    def test_tls(self):
        self.assert_scan("plan-pass", "CKV_AAC_PG_002", [RST_ADDRESS, TLS_ADDRESS], [])
        self.assert_scan("plan-fail", "CKV_AAC_PG_002", [], [RST_ADDRESS, TLS_ADDRESS])
        self.assert_scan("plan-unknown", "CKV_AAC_PG_002", [], [RST_ADDRESS, TLS_ADDRESS])

    def test_tags(self):
        self.assert_scan("plan-pass", "CKV_AAC_PG_003", [SERVER_ADDRESS, ENDPOINT_ADDRESS], [])
        self.assert_scan("plan-fail", "CKV_AAC_PG_003", [], [SERVER_ADDRESS, ENDPOINT_ADDRESS])
        self.assert_scan("plan-unknown", "CKV_AAC_PG_003", [], [SERVER_ADDRESS])


@unittest.skipUnless(os.environ.get("OPA") or shutil.which("opa"), "opa not available")
class OpaPlanTest(unittest.TestCase):
    def denials(self, fixture):
        process = subprocess.run(
            [os.environ.get("OPA", "opa"), "eval", "--format=json", "--input", str(TESTS / "fixtures" / f"{fixture}.json"),
             "--data", str(OPA), "data.postgresql.guardrails.deny"], capture_output=True, text=True, check=True)
        return sorted(m.split()[0] for m in json.loads(process.stdout)["result"][0]["expressions"][0]["value"])

    def test_plans(self):
        self.assertEqual(self.denials("plan-pass"), [])
        self.assertEqual(self.denials("plan-fail"), ["GR-001"] * 2 + ["GR-002"] * 2 + ["GR-003"] * 7)
        self.assertEqual(self.denials("plan-unknown"), ["GR-001"] + ["GR-002"] * 2 + ["GR-003"] * 4)


class UnitTest(unittest.TestCase):
    def test_public_access_must_be_explicitly_false(self):
        check = load("GR_001_postgresql_public_access")
        for value, expected in (([False], CheckResult.PASSED), ([True], CheckResult.FAILED), ([0], CheckResult.FAILED),
                                (["false"], CheckResult.FAILED), (["${var.x}"], CheckResult.FAILED), (None, CheckResult.FAILED)):
            with self.subTest(value=value):
                conf = {} if value is None else {"public_network_access_enabled": value}
                check.entity_type = SERVER
                self.assertEqual(check.scan_resource_conf(conf), expected)

    def test_tls_parameters(self):
        check = load("GR_002_postgresql_tls")
        cases = (
            ("require_secure_transport", "ON", CheckResult.PASSED),
            ("require_secure_transport", "off", CheckResult.FAILED),
            ("ssl_min_protocol_version", "TLSv1.3", CheckResult.PASSED),
            ("ssl_min_protocol_version", "TLSv1", CheckResult.FAILED),
            ("SSL_MIN_PROTOCOL_VERSION", "TLSv1.1", CheckResult.FAILED),
            ("ssl_min_protocol_version", "${var.x}", CheckResult.FAILED),
            ("log_connections", "off", CheckResult.UNKNOWN),
            ("${var.name}", "on", CheckResult.FAILED),
            ("true_after_unknown", "on", CheckResult.FAILED),
            (None, "on", CheckResult.FAILED),
        )
        for name, value, expected in cases:
            with self.subTest(name=name, value=value):
                self.assertEqual(check.scan_resource_conf({"name": [name], "value": [value]}), expected)

    def test_tags_and_private_endpoint_selection(self):
        check = load("GR_003_postgresql_tags")
        check.entity_type = SERVER
        self.assertEqual(check.scan_resource_conf({"tags": [TAGS]}), CheckResult.PASSED)
        for value in ("", " \t", None, "${var.owner}", "true_after_unknown"):
            with self.subTest(value=value):
                self.assertEqual(check.scan_resource_conf({"tags": [{**TAGS, "owner": value}]}), CheckResult.FAILED)
        self.assertEqual(check.scan_resource_conf({}), CheckResult.FAILED)
        check.entity_type = "azurerm_private_endpoint"
        connection = lambda **kw: {"private_service_connection": [kw]}
        self.assertEqual(check.scan_resource_conf(connection(subresource_names=[["registry"]])), CheckResult.UNKNOWN)
        # Unresolved or hidden target: it could be PostgreSQL, so require tags.
        for conf in (connection(subresource_names=[["postgresqlServer"]]), connection(subresource_names=["${var.x}"]),
                     connection(subresource_names=["true_after_unknown"]),
                     {"private_service_connection": ["${var.x}"]}, {}):
            with self.subTest(conf=conf):
                self.assertEqual(check.scan_resource_conf(conf), CheckResult.FAILED)


if __name__ == "__main__":
    unittest.main()
