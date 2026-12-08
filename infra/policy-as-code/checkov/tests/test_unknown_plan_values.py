"""Plan values that are unknown until apply must not slip past a Checkov check.

Runs the Checkov CLI with and without EVAL_TF_PLAN_AFTER_UNKNOWN, which changes
what a check sees for an unknown value.
"""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

CHECKS = Path(__file__).resolve().parents[1]
ENVIRONMENTS = ("", "true")


def plan(resources):
    """Build a synthetic plan from (type, name, known values, unknown flags)."""
    planned, changes = [], []
    for kind, name, values, unknown in resources:
        identity = {"address": f"{kind}.{name}", "mode": "managed", "type": kind, "name": name, "provider_name": "x"}
        planned.append({**identity, "values": values})
        changes.append({**identity, "change": {
            "actions": ["create"], "before": None, "after": values, "after_unknown": unknown}})
    return {"format_version": "1.2", "terraform_version": "1.17.3",
            "planned_values": {"root_module": {"resources": planned}}, "resource_changes": changes}


class UnknownPlanValuesTest(unittest.TestCase):
    def assert_all_fail(self, service, check_ids, resources):
        expected = sorted(f"{kind}.{name}" for kind, name, _, _ in resources)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "plan.json"
            path.write_text(json.dumps(plan(resources), indent=1), encoding="utf-8")
            for value in ENVIRONMENTS:
                process = subprocess.run(
                    [sys.executable, "-m", "checkov.main", "-f", str(path), "--framework", "terraform_plan",
                     "--external-checks-dir", str(CHECKS / service / "checks"), "--check", check_ids,
                     "--skip-download", "-o", "json"],
                    capture_output=True, text=True,
                    env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "EVAL_TF_PLAN_AFTER_UNKNOWN": value},
                )
                report = json.loads(process.stdout)
                failed = sorted({item["resource"] for item in report.get("results", {}).get("failed_checks", [])})
                with self.subTest(EVAL_TF_PLAN_AFTER_UNKNOWN=value):
                    self.assertEqual(failed, expected)

    def test_vnet_unknown_resource_type(self):
        self.assert_all_fail("vnet", "CKV_AAC_VNET_001", [
            ("azapi_resource", "x", {"body": {"properties": {"defaultOutboundAccess": True}}}, {"type": True}),
        ])

    def test_aks_unknown_resource_type(self):
        self.assert_all_fail("aks", "CKV_AAC_AKS_001,CKV_AAC_AKS_003", [
            ("azapi_resource", "x", {"body": {}}, {"type": True}),
        ])

    def test_postgresql_unknown_parameter_name_and_endpoint_target(self):
        self.assert_all_fail("postgresql", "CKV_AAC_PG_002,CKV_AAC_PG_003", [
            ("azurerm_postgresql_flexible_server_configuration", "x", {"value": "off"}, {"name": True}),
            ("azurerm_private_endpoint", "x", {"tags": {}, "private_service_connection": [{"name": "c"}]},
             {"private_service_connection": [{"subresource_names": True}]}),
        ])


if __name__ == "__main__":
    unittest.main()
