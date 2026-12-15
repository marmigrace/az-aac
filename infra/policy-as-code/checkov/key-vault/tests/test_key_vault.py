"""Key Vault Checkov and OPA controls on a plan of this repository's module.

plan-pass.json holds the managed resources from a mock-provider plan of
infra/terraform/modules/security/key-vault (Terraform 1.17.3, placeholder IDs,
no Azure call), with planned_values rebuilt from them. plan-fail.json is the same
plan with public access, bypass, RBAC, purge protection and the owner tag broken
by hand.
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
OPA = TESTS.parents[2] / "opa" / "key-vault"
VAULT = "azapi_resource.this"
ENDPOINT = 'azapi_resource.private_endpoints["vault"]'


def scan(fixture, check_id):
    """Run the Checkov CLI on a plan; return {result: [resource, ...]} without module prefixes."""
    process = subprocess.run(
        [sys.executable, "-m", "checkov.main", "-f", str(TESTS / "fixtures" / f"{fixture}.json"),
         "--framework", "terraform_plan", "--external-checks-dir", str(CHECKS), "--check", check_id,
         "--skip-download", "-o", "json"],
        capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    results = json.loads(process.stdout).get("results", {})
    return {key: sorted(item["resource"].removeprefix("module.vault.") for item in results.get(f"{key}_checks", []))
            for key in ("passed", "failed")}


class PlanTest(unittest.TestCase):
    def test_network(self):
        self.assertEqual(scan("plan-pass", "CKV_AAC_KV_001"), {"passed": [VAULT], "failed": []})
        self.assertEqual(scan("plan-fail", "CKV_AAC_KV_001"), {"passed": [], "failed": [VAULT]})

    def test_tags(self):
        self.assertEqual(scan("plan-pass", "CKV_AAC_KV_003"), {"passed": sorted([VAULT, ENDPOINT]), "failed": []})
        self.assertEqual(scan("plan-fail", "CKV_AAC_KV_003"), {"passed": [], "failed": sorted([VAULT, ENDPOINT])})


def load(name):
    spec = importlib.util.spec_from_file_location(f"kv_{name}", CHECKS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check


VAULT_TYPE = ["Microsoft.KeyVault/vaults@2026-02-01"]


class UnitTest(unittest.TestCase):
    def test_network_values_must_be_known_and_disabled(self):
        check = load("GR_001_key_vault_network")
        bad = [{"body": [{"properties": [{"publicNetworkAccess": [value]}]}]}
               for value in ("Enabled", "SecuredByPerimeter", "${var.x}", "true_after_unknown")]
        # Missing, and unknown above the value.
        bad += [{}, {"body": ["true_after_unknown"]}, {"body": [{}]}, {"body": [{"properties": ["${var.x}"]}]},
                {"body": [{"properties": [{}]}]}]
        for conf in bad:
            with self.subTest(conf=conf):
                self.assertEqual(check.scan_resource_conf({"type": VAULT_TYPE, **conf}), CheckResult.FAILED)
        # A type that is not known could be a vault. A child type is not one.
        for kind in ({}, {"type": ["${var.type}"]}, {"type": ["true_after_unknown"]}):
            with self.subTest(kind=kind):
                self.assertEqual(check.scan_resource_conf(kind), CheckResult.FAILED)
        child = {"type": ["Microsoft.KeyVault/vaults/secrets@2026-02-01"]}
        self.assertEqual(check.scan_resource_conf(child), CheckResult.UNKNOWN)

    def test_tags_blank_unknown_and_endpoint_selection(self):
        check = load("GR_003_key_vault_tags")
        tags = dict(cost_centre="shared", owner="team", environment="test", data_classification="internal")
        self.assertEqual(check.scan_resource_conf({"type": VAULT_TYPE, "tags": [tags]}), CheckResult.PASSED)
        for value in ("", " \t", None, "${var.owner}", "true_after_unknown"):
            with self.subTest(value=value):
                conf = {"type": VAULT_TYPE, "tags": [{**tags, "owner": value}]}
                self.assertEqual(check.scan_resource_conf(conf), CheckResult.FAILED)
        for conf in ({}, {"tags": ["true_after_unknown"]}):
            self.assertEqual(check.scan_resource_conf({"type": VAULT_TYPE, **conf}), CheckResult.FAILED)

        def endpoint(groups):
            body = [{"properties": [{"privateLinkServiceConnections": [{"properties": [{"groupIds": groups}]}]}]}]
            return {"type": ["Microsoft.Network/privateEndpoints@2025-05-01"], "body": body}

        self.assertEqual(check.scan_resource_conf(endpoint([["registry"]])), CheckResult.UNKNOWN)
        # A vault target, or one the plan cannot show, needs the tags.
        for conf in (endpoint([["vault"]]), endpoint(["${var.x}"]), endpoint(["true_after_unknown"]), endpoint([]),
                     {"type": ["Microsoft.Network/privateEndpoints@2025-05-01"]}):
            with self.subTest(conf=conf):
                self.assertEqual(check.scan_resource_conf(conf), CheckResult.FAILED)


@unittest.skipUnless(os.environ.get("OPA") or shutil.which("opa"), "opa not available")
class OpaPlanTest(unittest.TestCase):
    def denials(self, fixture):
        process = subprocess.run(
            [os.environ.get("OPA", "opa"), "eval", "--format=json", "--input", str(TESTS / "fixtures" / f"{fixture}.json"),
             "--data", str(OPA), "data.keyvault.guardrails.deny"], capture_output=True, text=True, check=True)
        return sorted(m.split()[0] for m in json.loads(process.stdout)["result"][0]["expressions"][0]["value"])

    def test_plans(self):
        self.assertEqual(self.denials("plan-pass"), [])
        self.assertEqual(self.denials("plan-fail"),
                         ["GR-001", "GR-003", "GR-003", "GR-005", "GR-006", "KV-STD-003", "KV-STD-004", "KV-STD-005"])


class AzurePolicyTest(unittest.TestCase):
    """Structure only. Azure has not evaluated these definitions."""

    def test_definitions_keep_the_guardrail_identifier_and_requirements(self):
        folder = TESTS.parents[2] / "azure-policy" / "key-vault"
        expected = {
            "GR-001-key-vault-public-access.json": ("GR-001", ["KV-STD-002"]),
            "GR-003-key-vault-tags.json": ("GR-003", ["KV-STD-007", "KV-REQ-007"]),
            "GR-005-key-vault-rbac.json": ("GR-005", ["KV-STD-004"]),
            "GR-006-key-vault-purge-protection.json": ("GR-006", ["KV-STD-005"]),
        }
        self.assertEqual(sorted(p.name for p in folder.glob("*.json")), sorted(expected))
        for name, (guardrail, requirements) in expected.items():
            properties = json.loads((folder / name).read_text())["properties"]
            self.assertEqual(properties["metadata"]["guardrail"], guardrail)
            self.assertEqual(properties["metadata"]["requirementIds"], requirements)
            if guardrail in {"GR-005", "GR-006"}:
                self.assertEqual(properties["policyRule"]["then"], {"effect": "Audit"})
            else:
                self.assertEqual(properties["parameters"]["effect"]["defaultValue"], "Audit")
            self.assertIn("Microsoft.KeyVault/vaults", json.dumps(properties["policyRule"]))


if __name__ == "__main__":
    unittest.main()
