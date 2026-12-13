"""Key Vault requirement proofs that the module's own tests cannot give.

Behaviour under test: the vault settings planned by
infra/terraform/modules/security/key-vault. The Azure Verified Module does not
output them, so a terraform test cannot assert them. This file copies the module
to a temporary folder, adds plan runs with mock providers and no assertions, runs
`terraform test -json -verbose` and reads the planned vault from the output. No Azure call is made.
`terraform init` downloads the module and providers, so it needs the network.

It is skipped when Terraform is not installed. A skip proves nothing.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
MODULE = ROOT / "infra/terraform/modules/security/key-vault"

SCENARIOS = """
mock_provider "azurerm" {}
mock_provider "azapi" {}

variables {
  name                       = "kv-example-test-001"
  parent_id                  = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001"
  location                   = "example-region"
  tenant_id                  = "00000000-0000-0000-0000-000000000000"
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001/subnets/snet-data-test-example-region-001"
  private_dns_zone_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/privateDnsZones/privatelink.vaultcore.azure.net"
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

run "exceptions" {
  command = plan
  variables {
    soft_delete_retention_days     = 7
    purge_protection               = false
    trusted_service_access_enabled = true
  }
}
"""

pytestmark = pytest.mark.skipif(shutil.which("terraform") is None, reason="terraform is not installed")


def planned_vault(message):
    """The vault's planned values from one test_plan message."""
    found = [c["change"]["after"] for c in message["test_plan"]["resource_changes"] if c["mode"] == "managed"]
    found = [v for v in found if v and str(v.get("type", "")).startswith("Microsoft.KeyVault/vaults@")]
    assert len(found) == 1, "expected exactly one vault"
    return found[0]


@pytest.fixture(scope="module")
def vaults(tmp_path_factory):
    """{run name: planned vault}."""
    copy = tmp_path_factory.mktemp("kv") / "key-vault"
    shutil.copytree(MODULE, copy, ignore=shutil.ignore_patterns(".terraform", ".terraform.lock.hcl"))
    (copy / "tests/planned.tftest.hcl").write_text(SCENARIOS)
    env = {k: v for k, v in os.environ.items() if k != "TF_DATA_DIR" and not k.startswith("TF_CLI_ARGS")}

    def terraform(*args):
        return subprocess.run(["terraform", f"-chdir={copy}", *args], env=env, capture_output=True, text=True, timeout=600)

    init = terraform("init", "-backend=false", "-input=false", "-no-color")
    assert init.returncode == 0, init.stdout + init.stderr
    done = terraform("test", "-json", "-verbose", "-filter=tests/planned.tftest.hcl")
    assert done.returncode == 0, done.stderr or done.stdout[-2000:]
    found = {}
    for line in done.stdout.splitlines():
        message = json.loads(line)
        if message["type"] == "test_plan":
            found[message["@testrun"]] = planned_vault(message)
    assert sorted(found) == ["defaults", "exceptions"]
    return found


def properties(vaults, run="defaults"):
    return vaults[run]["body"]["properties"]


def test_kv_std_002_public_access_off_and_rules_deny(vaults):
    assert properties(vaults)["publicNetworkAccess"] == "Disabled"
    assert properties(vaults)["networkAcls"]["defaultAction"] == "Deny"


def test_kv_std_003_trusted_service_bypass_off_unless_asked(vaults):
    assert properties(vaults)["networkAcls"]["bypass"] == "None"
    assert properties(vaults, "exceptions")["networkAcls"]["bypass"] == "AzureServices"


def test_kv_std_004_rbac_and_no_access_policies(vaults):
    assert properties(vaults)["enableRbacAuthorization"] is True
    assert properties(vaults)["accessPolicies"] == []


def test_kv_std_005_purge_protection_on_unless_asked(vaults):
    assert properties(vaults)["enablePurgeProtection"] is True
    # Turned off, the module sends no value rather than false, which Azure refuses.
    assert properties(vaults, "exceptions").get("enablePurgeProtection") is None


def test_kv_std_007_vault_tagged(vaults):
    tags = vaults["defaults"].get("tags") or {}
    assert all(str(tags.get(k, "")).strip() for k in ("cost_centre", "owner", "environment", "data_classification")), tags


def test_kv_std_009_retention_on_planned_vault(vaults):
    assert properties(vaults)["softDeleteRetentionInDays"] == 90
    assert properties(vaults, "exceptions")["softDeleteRetentionInDays"] == 7
