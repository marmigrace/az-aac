"""AKS requirement proofs that the module's own tests cannot give.

Behaviour under test: the cluster and node pools planned by
infra/terraform/modules/containers/kubernetes-service. The Azure Verified Module
does not output their settings, so a terraform test cannot assert them. This
file copies the module to a temporary folder, adds a plan run with mock providers
and no assertions, runs `terraform test -json -verbose` and reads the planned
resources from the output. No Azure call is made. `terraform init` downloads the
module and providers, so it needs the network.

It is skipped when Terraform is not installed. A skip proves nothing.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
MODULE = ROOT / "infra/terraform/modules/containers/kubernetes-service"
POLICY = ROOT / "infra/policy-as-code"
CLUSTER = "microsoft.containerservice/managedclusters"
POOL = CLUSTER + "/agentpools"
REQUIRED_TAGS = ("cost_centre", "owner", "environment", "data_classification")

SCENARIOS = """
mock_provider "azapi" {}
mock_provider "random" {}

variables {
  name                   = "aks-example-test-example-region-001"
  parent_id              = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001"
  location               = "example-region"
  node_subnet_id         = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001/subnets/snet-aks-test-example-region-001"
  identity_id            = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-example-test-example-region-001"
  admin_group_object_ids = ["00000000-0000-0000-0000-000000000000"]
  outbound_type          = "userDefinedRouting"
  system_node_pool       = { vm_size = "example-size" }
  user_node_pool         = { vm_size = "example-size" }
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "defaults" {
  command = plan
}
"""

pytestmark = pytest.mark.skipif(shutil.which("terraform") is None, reason="terraform is not installed")


@pytest.fixture(scope="module")
def changes(tmp_path_factory):
    """The planned resource_changes of the module with its defaults."""
    copy = tmp_path_factory.mktemp("aks") / "kubernetes-service"
    shutil.copytree(MODULE, copy, ignore=shutil.ignore_patterns(".terraform", ".terraform.lock.hcl"))
    (copy / "tests/planned.tftest.hcl").write_text(SCENARIOS)
    env = {k: v for k, v in os.environ.items() if k != "TF_DATA_DIR" and not k.startswith("TF_CLI_ARGS")}

    def terraform(*args):
        return subprocess.run(["terraform", f"-chdir={copy}", *args], env=env, capture_output=True, text=True, timeout=600)

    init = terraform("init", "-backend=false", "-input=false", "-no-color")
    assert init.returncode == 0, init.stdout + init.stderr
    done = terraform("test", "-json", "-verbose", "-filter=tests/planned.tftest.hcl")
    assert done.returncode == 0, done.stderr or done.stdout[-2000:]
    plans = [json.loads(line) for line in done.stdout.splitlines()]
    plans = [m["test_plan"]["resource_changes"] for m in plans if m["type"] == "test_plan"]
    assert len(plans) == 1
    return plans[0]


def planned(changes, resource_type, arm_type):
    """Planned values of the resources of one Terraform and Azure type."""
    return [
        c["change"]["after"] for c in changes
        if c["type"] == resource_type and c["mode"] == "managed"
        and str((c["change"]["after"] or {}).get("type", "")).split("@")[0].lower() == arm_type
    ]


def cluster(changes):
    (found,) = planned(changes, "azapi_resource", CLUSTER)
    return found


def system_pool(changes):
    """The system pool as sent at creation, and as the update resource keeps it."""
    (inline,) = cluster(changes)["body"]["properties"]["agentPoolProfiles"]
    (update,) = planned(changes, "azapi_update_resource", POOL)
    return [inline, update["body"]["properties"]]


def user_pool(changes):
    (found,) = planned(changes, "azapi_resource", POOL)
    return found["body"]["properties"]


def test_aks_std_001_the_cluster_is_private(changes):
    access = cluster(changes)["body"]["properties"]["apiServerAccessProfile"]
    assert access["enablePrivateCluster"] is True
    assert access["enablePrivateClusterPublicFQDN"] is False


def test_aks_std_002_entra_with_azure_rbac_and_no_local_accounts(changes):
    properties = cluster(changes)["body"]["properties"]
    assert properties["aadProfile"]["managed"] is True
    assert properties["aadProfile"]["enableAzureRBAC"] is True
    assert properties["disableLocalAccounts"] is True


def test_aks_std_003_the_tier_is_standard(changes):
    assert cluster(changes)["body"]["sku"]["tier"] == "Standard"


def test_aks_std_004_separate_zonal_system_and_user_pools(changes):
    pools = [(p, "System", 3) for p in system_pool(changes)] + [(user_pool(changes), "User", 2)]
    for pool, mode, minimum in pools:
        assert pool["mode"] == mode
        assert pool["enableAutoScaling"] is True and pool["minCount"] == minimum
        assert pool["availabilityZones"] == ["1", "2", "3"]


def test_aks_std_015_the_system_pool_keeps_three_nodes(changes):
    for pool in system_pool(changes):
        assert pool["mode"] == "System"
        assert pool["enableAutoScaling"] is True and pool["minCount"] >= 3


def test_aks_std_016_the_user_pool_keeps_two_nodes(changes):
    pool = user_pool(changes)
    assert pool["mode"] == "User"
    assert pool["enableAutoScaling"] is True and pool["minCount"] >= 2


def test_aks_std_018_every_pool_spans_at_least_two_zones(changes):
    for pool in [*system_pool(changes), user_pool(changes)]:
        assert len(pool["availabilityZones"]) >= 2


def test_aks_std_019_nodes_get_os_updates_managed_by_aks(changes):
    channel = cluster(changes)["body"]["properties"]["autoUpgradeProfile"]["nodeOSUpgradeChannel"]
    assert channel in ("NodeImage", "SecurityPatch")


def test_aks_std_005_cluster_and_node_os_upgrade_automatically(changes):
    channels = cluster(changes)["body"]["properties"]["autoUpgradeProfile"]
    assert channels == {"upgradeChannel": "stable", "nodeOSUpgradeChannel": "NodeImage"}


def test_aks_std_008_cluster_and_every_pool_are_tagged(changes):
    found = [cluster(changes)["tags"], user_pool(changes)["tags"], *(p["tags"] for p in system_pool(changes))]
    for tags in found:
        assert all(str(tags.get(name, "")).strip() for name in REQUIRED_TAGS), tags


def test_aks_std_009_no_pool_gives_nodes_a_public_ip(changes):
    for pool in [*system_pool(changes), user_pool(changes)]:
        assert pool["enableNodePublicIP"] is False


def test_aks_std_013_local_accounts_are_disabled(changes):
    assert cluster(changes)["body"]["properties"]["disableLocalAccounts"] is True


def test_aks_std_017_the_system_pool_has_the_critical_addons_taint(changes):
    for pool in system_pool(changes):
        assert "CriticalAddonsOnly=true:NoSchedule" in pool["nodeTaints"]


def test_aks_std_022_networking_is_azure_cni_overlay_not_kubenet(changes):
    network = cluster(changes)["body"]["properties"]["networkProfile"]
    assert network["networkPlugin"] == "azure"
    assert network["networkPluginMode"] == "overlay"


def test_aks_std_025_oidc_issuer_and_workload_identity_are_on(changes):
    properties = cluster(changes)["body"]["properties"]
    assert properties["oidcIssuerProfile"]["enabled"] is True
    assert properties["securityProfile"]["workloadIdentity"]["enabled"] is True


def test_aks_std_036_a_network_policy_engine_is_set(changes):
    assert cluster(changes)["body"]["properties"]["networkProfile"]["networkPolicy"] == "cilium"


def test_the_policy_checks_accept_what_the_module_plans(changes, tmp_path):
    """OPA and Checkov run on the planned resources, not on a saved fixture."""
    if shutil.which("opa") is None:
        pytest.skip("opa is not installed")
    plan = tmp_path / "plan.json"
    # Checkov reads planned_values; OPA reads resource_changes.
    resources = [
        {"address": c["address"], "mode": c["mode"], "type": c["type"], "name": c["name"], "values": c["change"]["after"]}
        for c in changes if c["mode"] == "managed"
    ]
    plan.write_text(json.dumps({"format_version": "1.2", "terraform_version": "1.9.0", "resource_changes": changes,
                                "planned_values": {"root_module": {"resources": resources}}}))
    denied = subprocess.run(
        ["opa", "eval", "--format=json", "--input", str(plan), "--data", str(POLICY / "opa/aks"),
         "data.aks.guardrails.deny"], capture_output=True, text=True, check=True)
    assert json.loads(denied.stdout)["result"][0]["expressions"][0]["value"] == []
    scan = subprocess.run(
        [sys.executable, "-m", "checkov.main", "-f", str(plan), "--framework", "terraform_plan",
         "--external-checks-dir", str(POLICY / "checkov/aks/checks"), "--check", "CKV_AAC_AKS_001,CKV_AAC_AKS_003",
         "--skip-download", "-o", "json"],
        capture_output=True, text=True, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"})
    summary = json.loads(scan.stdout)["summary"]
    # The cluster, the user pool and the system pool update, for each of two checks.
    assert (summary["passed"], summary["failed"]) == (6, 0), summary
