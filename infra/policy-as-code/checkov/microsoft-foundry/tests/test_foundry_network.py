"""GR-001 FND-STD-001. Synthetic plan scans and Azure definition shape only."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from checkov.common.models.enums import CheckResult

CHECKS = Path(__file__).resolve().parents[1] / "checks"
DEFINITION = CHECKS.parents[2] / "azure-policy" / "microsoft-foundry" / "GR-001-microsoft-foundry-public-access.json"
FLAG = "public_network_access_enabled"
RESOURCE = "azurerm_cognitive_account"
SCOPE = {'kind': 'AIServices'}


def load_check():
    spec = importlib.util.spec_from_file_location("foundry_network", CHECKS / "GR_001_foundry_network.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check


scan = load_check().scan_resource_conf


class NetworkTest(unittest.TestCase):
    def test_fnd_std_001_only_explicit_false_passes(self):
        scope = {key: [value] for key, value in SCOPE.items()}
        self.assertEqual(scan({**scope, FLAG: [False]}), CheckResult.PASSED)
        self.assertEqual(scan(scope), CheckResult.FAILED)
        for value in (None, [], [None], [0], ["false"], [True], [False, True], ["true_after_unknown"]):
            self.assertEqual(scan({**scope, FLAG: value}), CheckResult.FAILED)

    def test_kind_scope(self):
        for kind in (None, [], [None], ["true_after_unknown"], ["${var.kind}"], ["AIServices", "OpenAI"]):
            self.assertEqual(scan({"kind": kind, FLAG: [False]}), CheckResult.FAILED)
        self.assertEqual(scan({"kind": ["OpenAI"], FLAG: [True]}), CheckResult.UNKNOWN)
        self.assertEqual(scan({"kind": ["aiservices"], FLAG: [True]}), CheckResult.FAILED)

    def test_azure_policy_structure(self):
        policy = json.loads(DEFINITION.read_text(encoding="utf-8"))["properties"]
        self.assertEqual(policy["metadata"]["guardrail"], "GR-001")
        self.assertEqual(policy["metadata"]["requirementIds"], ["FND-STD-001"])
        self.assertEqual(policy["parameters"]["effect"]["defaultValue"], "Audit")
        self.assertEqual(policy["policyRule"]["then"], {"effect": "[parameters('effect')]"})
        fields = [
            {"field": "type", "equals": "Microsoft.CognitiveServices/accounts"},
            {"field": "kind", "equals": "AIServices"},
            {"field": "Microsoft.CognitiveServices/accounts/publicNetworkAccess", "notEquals": "Disabled"},
        ]
        self.assertEqual(policy["policyRule"]["if"], {"allOf": fields})

    def test_checkov_terraform_plan(self):
        fixtures = {
            "private": ({**SCOPE, FLAG: False}, {}),
            "public": ({**SCOPE, FLAG: True}, {}),
            "unknown": (SCOPE, {FLAG: True}),
        }
        fixtures["kind_unknown"] = ({FLAG: False}, {"kind": True})
        fixtures["unrelated"] = ({"kind": "OpenAI", FLAG: True}, {})

        planned, changes = [], []
        for name, (values, unknown) in fixtures.items():
            identity = {"address": f"{RESOURCE}.{name}", "name": name, "mode": "managed",
                        "type": RESOURCE, "provider_name": "registry.terraform.io/hashicorp/azurerm"}
            planned.append({**identity, "values": values})
            change = {"actions": ["create"], "before": None, "after": values, "after_unknown": unknown}
            changes.append({**identity, "change": change})
        plan = {"format_version": "1.2", "terraform_version": "1.17.3", "resource_changes": changes,
                "planned_values": {"root_module": {"resources": planned}}}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "synthetic.json"
            path.write_text(json.dumps(plan, indent=2), encoding="utf-8")
            for mode in ("", "true"):
                with self.subTest(after_unknown=mode):
                    run = subprocess.run(
                        [sys.executable, "-m", "checkov.main", "-f", str(path), "--framework", "terraform_plan",
                         "--external-checks-dir", str(CHECKS), "--check", "CKV_AAC_FND_001",
                         "--skip-download", "-o", "json"],
                        capture_output=True, text=True, env={**os.environ, "EVAL_TF_PLAN_AFTER_UNKNOWN": mode},
                    )
                    self.assertEqual(run.returncode, 1, run.stderr)
                    results = json.loads(run.stdout)["results"]
                    passed = {item["resource"] for item in results["passed_checks"]}
                    failed = {item["resource"] for item in results["failed_checks"]}
                    self.assertEqual(passed, {RESOURCE + ".private"})
                    self.assertEqual(failed, {RESOURCE + ".public", RESOURCE + ".unknown", RESOURCE + ".kind_unknown"})
