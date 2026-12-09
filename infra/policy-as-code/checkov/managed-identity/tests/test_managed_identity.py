"""Managed identity Checkov and OPA controls on a plan of this repository's module.

plan-pass.json holds the managed resources from a mock-provider plan of
infra/terraform/modules/security/managed-identity (Terraform 1.17.3, placeholder
IDs, no Azure call), with planned_values rebuilt from them. plan-fail.json is the
same plan with the owner tag blank.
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
OPA = TESTS.parents[2] / "opa" / "managed-identity"
IDENTITY = "module.identity.azurerm_user_assigned_identity.this"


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
    def test_tags(self):
        self.assertEqual(scan("plan-pass", "CKV_AAC_MI_003"), {"passed": [IDENTITY], "failed": []})
        self.assertEqual(scan("plan-fail", "CKV_AAC_MI_003"), {"passed": [], "failed": [IDENTITY]})


def load(name):
    spec = importlib.util.spec_from_file_location(f"mi_{name}", CHECKS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check


class UnitTest(unittest.TestCase):
    def test_tags_blank_unknown_and_missing(self):
        check = load("GR_003_managed_identity_tags")
        tags = dict(cost_centre="shared", owner="team", environment="test", data_classification="internal")
        self.assertEqual(check.scan_resource_conf({"tags": [tags]}), CheckResult.PASSED)
        for value in ("", " \t", None, "${var.owner}", "true_after_unknown"):
            with self.subTest(value=value):
                self.assertEqual(check.scan_resource_conf({"tags": [{**tags, "owner": value}]}), CheckResult.FAILED)
        for conf in ({}, {"tags": ["true_after_unknown"]}, {"tags": [{"owner": "team"}]}):
            with self.subTest(conf=conf):
                self.assertEqual(check.scan_resource_conf(conf), CheckResult.FAILED)


@unittest.skipUnless(os.environ.get("OPA") or shutil.which("opa"), "opa not available")
class OpaPlanTest(unittest.TestCase):
    def denials(self, fixture):
        process = subprocess.run(
            [os.environ.get("OPA", "opa"), "eval", "--format=json", "--input", str(TESTS / "fixtures" / f"{fixture}.json"),
             "--data", str(OPA), "data.managedidentity.guardrails.deny"], capture_output=True, text=True, check=True)
        return sorted(m.split()[0] for m in json.loads(process.stdout)["result"][0]["expressions"][0]["value"])

    def test_plans(self):
        self.assertEqual(self.denials("plan-pass"), [])
        self.assertEqual(self.denials("plan-fail"), ["GR-003"])


class AzurePolicyTest(unittest.TestCase):
    """Structure only. Azure has not evaluated this definition."""

    def test_definition_keeps_the_guardrail_identifier_and_requirement(self):
        folder = TESTS.parents[2] / "azure-policy" / "managed-identity"
        self.assertEqual([p.name for p in folder.glob("*.json")], ["GR-003-managed-identity-tags.json"])
        properties = json.loads((folder / "GR-003-managed-identity-tags.json").read_text())["properties"]
        self.assertEqual(properties["metadata"]["guardrail"], "GR-003")
        self.assertEqual(properties["metadata"]["requirementIds"], ["MI-STD-019"])
        self.assertEqual(properties["parameters"]["effect"]["defaultValue"], "Audit")
        self.assertIn("Microsoft.ManagedIdentity/userAssignedIdentities", json.dumps(properties["policyRule"]))


if __name__ == "__main__":
    unittest.main()
