"""Blob storage Checkov and OPA controls on plans of this repository's module.

The plans in fixtures/ are built by hand to the shape of a plan of
infra/terraform/modules/data/blob-storage (placeholder IDs, no Azure call). They
are not saved plans from Terraform. plan-fail.json breaks public access, TLS,
secure transfer, the owner tag and the lock. plan-unknown.json leaves the checked
values unknown until apply.
"""

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

from checkov.common.models.enums import CheckResult

TESTS = Path(__file__).resolve().parent
CHECKS = TESTS.parent / "checks"
OPA = TESTS.parents[2] / "opa" / "blob-storage"
ACCOUNT = "module.blob_storage.azurerm_storage_account.this"
ENDPOINT = "module.blob_storage.azurerm_private_endpoint.blob"


def load(name):
    spec = importlib.util.spec_from_file_location(f"blob_{name}", CHECKS / f"{name}.py")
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
    def test_network(self):
        self.assertEqual(scan("plan-pass", "CKV_AAC_BLOB_001"), {"passed": [ACCOUNT], "failed": []})
        self.assertEqual(scan("plan-fail", "CKV_AAC_BLOB_001"), {"passed": [], "failed": [ACCOUNT]})

    def test_unknown_values_fail(self):
        # Checkov drops unknown values by default, or marks them when this variable is set.
        for env in ({"EVAL_TF_PLAN_AFTER_UNKNOWN": ""}, {"EVAL_TF_PLAN_AFTER_UNKNOWN": "true"}):
            with self.subTest(env=env):
                for check_id in ("CKV_AAC_BLOB_001", "CKV_AAC_BLOB_002", "CKV_AAC_BLOB_003"):
                    self.assertIn(ACCOUNT, scan("plan-unknown", check_id, env)["failed"], check_id)

    def test_tags(self):
        self.assertEqual(scan("plan-pass", "CKV_AAC_BLOB_003"), {"passed": sorted([ACCOUNT, ENDPOINT]), "failed": []})
        self.assertEqual(scan("plan-fail", "CKV_AAC_BLOB_003"), {"passed": [], "failed": sorted([ACCOUNT, ENDPOINT])})

    def test_tls_and_secure_transfer(self):
        self.assertEqual(scan("plan-pass", "CKV_AAC_BLOB_002"), {"passed": [ACCOUNT], "failed": []})
        self.assertEqual(scan("plan-fail", "CKV_AAC_BLOB_002"), {"passed": [], "failed": [ACCOUNT]})


class UnitTest(unittest.TestCase):
    def test_tags_must_be_non_blank_on_the_account(self):
        check = load("GR_003_blob_storage_tags")
        check.entity_type = "azurerm_storage_account"
        tags = dict(cost_centre="shared", owner="team", environment="test", data_classification="internal")
        self.assertEqual(check.scan_resource_conf({"tags": [tags]}), CheckResult.PASSED)
        self.assertEqual(check.scan_resource_conf({"tags": [{**tags, "owner": " \t"}]}), CheckResult.FAILED)

    def test_minimum_tls_must_be_1_2_or_higher(self):
        check = load("GR_002_blob_storage_tls")
        good = {"https_traffic_only_enabled": [True]}
        self.assertEqual(check.scan_resource_conf({**good, "min_tls_version": ["TLS1_2"]}), CheckResult.PASSED)
        self.assertEqual(check.scan_resource_conf({**good, "min_tls_version": ["TLS1_0"]}), CheckResult.FAILED)
        self.assertEqual(check.scan_resource_conf({"min_tls_version": ["TLS1_2"]}), CheckResult.FAILED)

    def test_public_network_access_must_be_explicitly_false(self):
        check = load("GR_001_blob_storage_network")
        self.assertEqual(check.scan_resource_conf({"public_network_access_enabled": [False]}), CheckResult.PASSED)
        self.assertEqual(check.scan_resource_conf({"public_network_access_enabled": [True]}), CheckResult.FAILED)


@unittest.skipUnless(os.environ.get("OPA") or shutil.which("opa"), "opa not available")
class OpaPlanTest(unittest.TestCase):
    def denials(self, fixture):
        process = subprocess.run(
            [os.environ.get("OPA", "opa"), "eval", "--format=json", "--input", str(TESTS / "fixtures" / f"{fixture}.json"),
             "--data", str(OPA), "data.blobstorage.guardrails.deny"], capture_output=True, text=True, check=True)
        return sorted(m.split()[0] for m in json.loads(process.stdout)["result"][0]["expressions"][0]["value"])

    def test_plans(self):
        self.assertEqual(self.denials("plan-pass"), [])
        self.assertEqual(self.denials("plan-fail"), ["BLOB-STD-006"] + ["GR-001"] + ["GR-002"] * 2 + ["GR-003"] * 2 + ["GR-004"])
        self.assertEqual(self.denials("plan-unknown"), ["GR-001"] + ["GR-002"] * 2 + ["GR-003"] * 4 + ["GR-004"])


if __name__ == "__main__":
    unittest.main()
