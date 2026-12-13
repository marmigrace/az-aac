"""Log Analytics Checkov and OPA controls on a plan of this repository's module.

plan-pass.json holds the managed resources from a mock-provider plan of
infra/terraform/modules/management/log-analytics-workspace (placeholder IDs, no
Azure call), with planned_values rebuilt from them. plan-fail.json is the same
plan with public access for query and ingestion on, the owner tag blank and the
lock left out.
"""

import importlib.util
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

from checkov.common.models.enums import CheckResult

TESTS = Path(__file__).resolve().parent
CHECKS = TESTS.parent / "checks"
WORKSPACE = "azapi_resource.this"


def scan(fixture, check_id):
    """Run the Checkov CLI on a plan; return {result: [resource, ...]} without module prefixes."""
    process = subprocess.run(
        [sys.executable, "-m", "checkov.main", "-f", str(TESTS / "fixtures" / f"{fixture}.json"),
         "--framework", "terraform_plan", "--external-checks-dir", str(CHECKS), "--check", check_id,
         "--skip-download", "-o", "json"],
        capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
    )
    results = json.loads(process.stdout).get("results", {})
    return {key: sorted(item["resource"].removeprefix("module.workspace.") for item in results.get(f"{key}_checks", []))
            for key in ("passed", "failed")}


class PlanTest(unittest.TestCase):
    def test_network(self):
        self.assertEqual(scan("plan-pass", "CKV_AAC_LAW_001"), {"passed": [WORKSPACE], "failed": []})
        self.assertEqual(scan("plan-fail", "CKV_AAC_LAW_001"), {"passed": [], "failed": [WORKSPACE]})


    def test_tags(self):
        self.assertEqual(scan("plan-pass", "CKV_AAC_LAW_003"), {"passed": [WORKSPACE], "failed": []})
        self.assertEqual(scan("plan-fail", "CKV_AAC_LAW_003"), {"passed": [], "failed": [WORKSPACE]})


def load(name):
    spec = importlib.util.spec_from_file_location(f"law_{name}", CHECKS / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.check


WORKSPACE_TYPE = ["Microsoft.OperationalInsights/workspaces@2025-07-01"]


class UnitTest(unittest.TestCase):
    def test_network_both_settings_disabled_passes(self):
        check = load("GR_001_log_analytics_network")
        properties = {"publicNetworkAccessForQuery": ["Disabled"], "publicNetworkAccessForIngestion": ["Disabled"]}
        conf = {"type": WORKSPACE_TYPE, "body": [{"properties": [properties]}]}
        self.assertEqual(check.scan_resource_conf(conf), CheckResult.PASSED)


    def test_network_query_enabled_fails(self):
        check = load("GR_001_log_analytics_network")
        properties = {"publicNetworkAccessForQuery": ["Enabled"], "publicNetworkAccessForIngestion": ["Disabled"]}
        conf = {"type": WORKSPACE_TYPE, "body": [{"properties": [properties]}]}
        self.assertEqual(check.scan_resource_conf(conf), CheckResult.FAILED)

    def test_network_ingestion_enabled_fails(self):
        check = load("GR_001_log_analytics_network")
        properties = {"publicNetworkAccessForQuery": ["Disabled"], "publicNetworkAccessForIngestion": ["Enabled"]}
        conf = {"type": WORKSPACE_TYPE, "body": [{"properties": [properties]}]}
        self.assertEqual(check.scan_resource_conf(conf), CheckResult.FAILED)

    def test_network_missing_and_unknown_values_fail(self):
        check = load("GR_001_log_analytics_network")
        both = {"publicNetworkAccessForQuery": ["Disabled"], "publicNetworkAccessForIngestion": ["Disabled"]}
        bad = [{}, {"body": ["true_after_unknown"]}, {"body": [{}]}, {"body": [{"properties": ["${var.x}"]}]},
               {"body": [{"properties": [{}]}]},
               {"body": [{"properties": [{**both, "publicNetworkAccessForQuery": ["true_after_unknown"]}]}]},
               {"body": [{"properties": [{k: v for k, v in both.items() if k != "publicNetworkAccessForIngestion"}]}]}]
        for conf in bad:
            with self.subTest(conf=conf):
                self.assertEqual(check.scan_resource_conf({"type": WORKSPACE_TYPE, **conf}), CheckResult.FAILED)

    def test_network_a_type_that_is_not_known_fails(self):
        check = load("GR_001_log_analytics_network")
        for conf in ({}, {"type": ["${var.type}"]}, {"type": ["true_after_unknown"]}):
            with self.subTest(conf=conf):
                self.assertEqual(check.scan_resource_conf(conf), CheckResult.FAILED)

    def test_tags_all_four_present_pass(self):
        check = load("GR_003_log_analytics_tags")
        tags = dict(cost_centre="shared", owner="team", environment="test", data_classification="internal")
        self.assertEqual(check.scan_resource_conf({"type": WORKSPACE_TYPE, "tags": [tags]}), CheckResult.PASSED)

    def test_tags_blank_owner_fails(self):
        check = load("GR_003_log_analytics_tags")
        tags = dict(cost_centre="shared", owner=" \t", environment="test", data_classification="internal")
        self.assertEqual(check.scan_resource_conf({"type": WORKSPACE_TYPE, "tags": [tags]}), CheckResult.FAILED)

    def test_tags_missing_cost_centre_fails(self):
        check = load("GR_003_log_analytics_tags")
        tags = dict(owner="team", environment="test", data_classification="internal")
        self.assertEqual(check.scan_resource_conf({"type": WORKSPACE_TYPE, "tags": [tags]}), CheckResult.FAILED)

    def test_tags_unresolved_environment_fails(self):
        check = load("GR_003_log_analytics_tags")
        tags = dict(cost_centre="shared", owner="team", environment="true_after_unknown", data_classification="internal")
        self.assertEqual(check.scan_resource_conf({"type": WORKSPACE_TYPE, "tags": [tags]}), CheckResult.FAILED)

    def test_tags_blank_data_classification_fails(self):
        check = load("GR_003_log_analytics_tags")
        tags = dict(cost_centre="shared", owner="team", environment="test", data_classification="")
        self.assertEqual(check.scan_resource_conf({"type": WORKSPACE_TYPE, "tags": [tags]}), CheckResult.FAILED)

    def test_tags_unresolved_variable_value_fails(self):
        # A value Checkov could not resolve keeps its ${...} text, so it is never a pass.
        check = load("GR_003_log_analytics_tags")
        tags = dict(cost_centre="shared", owner="${var.owner}", environment="test", data_classification="internal")
        self.assertEqual(check.scan_resource_conf({"type": WORKSPACE_TYPE, "tags": [tags]}), CheckResult.FAILED)

    def test_tags_not_a_dict_fails(self):
        check = load("GR_003_log_analytics_tags")
        for tags in ("true_after_unknown", None, "${var.tags}"):
            with self.subTest(tags=tags):
                self.assertEqual(check.scan_resource_conf({"type": WORKSPACE_TYPE, "tags": [tags]}), CheckResult.FAILED)

    def test_tags_unresolved_value_in_any_required_tag_fails(self):
        check = load("GR_003_log_analytics_tags")
        base = dict(cost_centre="shared", owner="team", environment="test", data_classification="internal")
        for key in base:
            for value in ("${var.x}", "true_after_unknown"):
                with self.subTest(key=key, value=value):
                    conf = {"type": WORKSPACE_TYPE, "tags": [{**base, key: value}]}
                    self.assertEqual(check.scan_resource_conf(conf), CheckResult.FAILED)

    def test_tags_other_types_are_not_this_checks_business(self):
        check = load("GR_003_log_analytics_tags")
        conf = {"type": ["Microsoft.Authorization/locks@2020-05-01"]}
        self.assertEqual(check.scan_resource_conf(conf), CheckResult.UNKNOWN)

    def test_network_other_types_are_not_this_checks_business(self):
        check = load("GR_001_log_analytics_network")
        conf = {"type": ["Microsoft.Authorization/locks@2020-05-01"]}
        self.assertEqual(check.scan_resource_conf(conf), CheckResult.UNKNOWN)


class AzurePolicyTest(unittest.TestCase):
    """Structure only. Azure has not evaluated these definitions."""

    FOLDER = TESTS.parents[2] / "azure-policy" / "log-analytics"
    # The lock is a requirement control, not a guardrail, so it lives beside the
    # guardrail folder: check_guardrail_coverage.py allows only GR files there.
    REQUIREMENTS = TESTS.parents[2] / "azure-policy-requirements" / "log-analytics"
    EXPECTED = {
        FOLDER / "GR-001-log-analytics-public-access.json": ("GR-001", ["LAW-STD-005", "LAW-STD-006"]),
        FOLDER / "GR-003-log-analytics-tags.json": ("GR-003", ["LAW-STD-027"]),
        FOLDER / "GR-007-log-analytics-retention.json": ("GR-007", ["LAW-STD-017"]),
        REQUIREMENTS / "LAW-STD-016-log-analytics-lock.json": (None, ["LAW-STD-016"]),
    }

    def test_definitions_keep_the_identifier_and_requirements(self):
        self.assertEqual(sorted(p.name for p in self.FOLDER.glob("*.json")), sorted(p.name for p in self.EXPECTED if p.parent == self.FOLDER))
        for path, (guardrail, requirements) in self.EXPECTED.items():
            properties = json.loads(path.read_text())["properties"]
            self.assertEqual(properties["metadata"].get("guardrail"), guardrail)
            self.assertEqual(properties["metadata"]["requirementIds"], requirements)
            self.assertEqual(properties["metadata"]["aliasStatus"], "unverified")
            self.assertIn("Microsoft.OperationalInsights/workspaces", json.dumps(properties["policyRule"]))

    def test_definitions_default_to_audit(self):
        for path in self.EXPECTED:
            effect = json.loads(path.read_text())["properties"]["parameters"]["effect"]
            self.assertIn(effect["defaultValue"], ("Audit", "AuditIfNotExists"))
            self.assertNotIn("Deny", effect["allowedValues"])


if __name__ == "__main__":
    unittest.main()
