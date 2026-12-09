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
OPA = TESTS.parents[2] / "opa" / "aks"
CLUSTER = "module.k.module.cluster.azapi_resource.this"
POOL = 'module.k.module.cluster.module.nodepools["user"].azapi_resource.this[0]'
UPDATE = "module.k.module.cluster.azapi_update_resource.default_agent_pool[0]"
CLUSTER_TYPE = "Microsoft.ContainerService/managedClusters@2026-03-01"
POOL_TYPE = "Microsoft.ContainerService/managedClusters/agentPools@2026-01-02-preview"
TAGS = dict(cost_centre="shared", owner="team", environment="test", data_classification="internal")


def load(name):
    spec = importlib.util.spec_from_file_location(f"aks_{name}", CHECKS / f"{name}.py")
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
        for fixture in ("plan-avm-pass", "plan-avm-untagged-pool"):
            self.assert_scan(fixture, "CKV_AAC_AKS_001", [CLUSTER, POOL, UPDATE], [])
        self.assert_scan("plan-avm-fail", "CKV_AAC_AKS_001", [], [CLUSTER, POOL, UPDATE])

    def test_tags(self):
        self.assert_scan("plan-avm-pass", "CKV_AAC_AKS_003", [CLUSTER, POOL, UPDATE], [])
        # This fixture is a plan with an untagged user node pool.
        self.assert_scan("plan-avm-untagged-pool", "CKV_AAC_AKS_003", [CLUSTER, UPDATE], [POOL])
        self.assert_scan("plan-avm-fail", "CKV_AAC_AKS_003", [], [CLUSTER, POOL, UPDATE])


@unittest.skipUnless(os.environ.get("OPA") or __import__("shutil").which("opa"), "opa not available")
class OpaPlanTest(unittest.TestCase):
    def denials(self, fixture):
        process = subprocess.run(
            [os.environ.get("OPA", "opa"), "eval", "--format=json", "--input", str(TESTS / "fixtures" / f"{fixture}.json"),
             "--data", str(OPA), "data.aks.guardrails.deny"], capture_output=True, text=True, check=True)
        return json.loads(process.stdout)["result"][0]["expressions"][0]["value"]

    def test_avm_plans(self):
        self.assertEqual(self.denials("plan-avm-pass"), [])
        untagged = self.denials("plan-avm-untagged-pool")
        self.assertEqual(len(untagged), 4)
        self.assertTrue(all(m.startswith("GR-003 " + POOL) for m in untagged), untagged)
        self.assertEqual({m.split()[0] for m in self.denials("plan-avm-fail")}, {"GR-001", "GR-003"})


class UnitTest(unittest.TestCase):
    def test_network(self):
        check = load("GR_001_aks_network")

        def run(kind, properties, entity="azapi_resource"):
            check.entity_type = entity
            return check.scan_resource_conf({"type": [kind], "body": [{"properties": properties}]})

        private = {"apiServerAccessProfile": {"enablePrivateCluster": True}}
        self.assertEqual(run(CLUSTER_TYPE, private), CheckResult.PASSED)
        for properties in ({}, {"apiServerAccessProfile": {"enablePrivateCluster": False}},
                           {**private, "agentPoolProfiles": [{"name": "a"}]},
                           {**private, "agentPoolProfiles": "${var.pools}"}, "${var.properties}"):
            with self.subTest(properties=properties):
                self.assertEqual(run(CLUSTER_TYPE, properties), CheckResult.FAILED)
        for value, expected in ((False, CheckResult.PASSED), (True, CheckResult.FAILED), (None, CheckResult.FAILED)):
            self.assertEqual(run(POOL_TYPE, {"enableNodePublicIP": value}), expected)
        # Checkov drops values unknown at plan time, so a missing value must fail.
        self.assertEqual(run(CLUSTER_TYPE, {"kubernetesVersion": "1"}, "azapi_update_resource"), CheckResult.FAILED)
        self.assertEqual(run(POOL_TYPE, {}, "azapi_update_resource"), CheckResult.FAILED)
        self.assertEqual(run(POOL_TYPE, {"enableNodePublicIP": False}, "azapi_update_resource"), CheckResult.PASSED)
        self.assertEqual(run(POOL_TYPE, {"enableNodePublicIP": True}, "azapi_update_resource"), CheckResult.FAILED)
        self.assertEqual(run("Microsoft.Authorization/locks@2020-05-01", {}), CheckResult.UNKNOWN)
        for kind in ("${var.type}", "true_after_unknown", "terraform_data.x.output"):
            self.assertEqual(run(kind, {}), CheckResult.FAILED)
        self.assertEqual(check.scan_resource_conf({"body": [{}]}), CheckResult.FAILED)

    def test_tags(self):
        check = load("GR_003_aks_tags")
        check.entity_type = "azapi_resource"
        cluster = lambda **extra: check.scan_resource_conf({"type": [CLUSTER_TYPE], **extra})
        self.assertEqual(cluster(tags=[TAGS], body=[{"properties": {}}]), CheckResult.PASSED)
        self.assertEqual(cluster(tags=[{**TAGS, "owner": " "}]), CheckResult.FAILED)
        self.assertEqual(cluster(tags=[TAGS], body=[{"properties": {"agentPoolProfiles": [{"name": "a"}]}}]), CheckResult.FAILED)
        self.assertEqual(check.scan_resource_conf({"type": [POOL_TYPE], "body": [{"properties": {}}]}), CheckResult.FAILED)
        self.assertEqual(cluster(tags=[{**TAGS, "owner": "true_after_unknown"}]), CheckResult.FAILED)
        self.assertEqual(check.scan_resource_conf({"type": ["true_after_unknown"]}), CheckResult.FAILED)
        check.entity_type = "azapi_update_resource"
        self.assertEqual(check.scan_resource_conf({"type": [POOL_TYPE], "body": [{"properties": {}}]}), CheckResult.FAILED)
        self.assertEqual(check.scan_resource_conf({"type": [POOL_TYPE], "body": [{"properties": {"tags": TAGS}}]}), CheckResult.PASSED)
        self.assertEqual(check.scan_resource_conf({"type": [POOL_TYPE], "body": ["${var.body}"]}), CheckResult.FAILED)


if __name__ == "__main__":
    unittest.main()
