"""PostgreSQL requirement proofs that the module's own tests cannot give.

Behaviour under test: the server settings planned by
infra/terraform/modules/data/postgresql-flexible-server. The Azure Verified
Module outputs its private endpoints but not the server's settings, so a
terraform test cannot assert them. This file copies the module to a temporary
folder, adds plan runs with mock providers and no assertions, runs
`terraform test -json -verbose` and reads the planned resources from the
output. No Azure call is made. `terraform init` downloads the module and
providers, so it needs the network.

It is skipped when Terraform is not installed. A skip proves nothing.
"""

import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
MODULE = ROOT / "infra/terraform/modules/data/postgresql-flexible-server"

SCENARIOS = """
mock_provider "azurerm" {}
mock_provider "azapi" {}
mock_provider "random" {}

variables {
  name                = "pgsql-example-test-example-region-001"
  resource_group_name = "rg-example-test-example-region-001"
  location            = "example-region"
  sku_name            = "GP_Standard_D4ds_v5"
  server_version      = "16"
  storage_mb          = 131072
  entra_administrator = {
    tenant_id      = "00000000-0000-0000-0000-000000000000"
    object_id      = "00000000-0000-0000-0000-000000000000"
    principal_name = "example-database-admins"
  }
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001/subnets/snet-data-test-example-region-001"
  private_dns_zone_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/privateDnsZones/privatelink.postgres.database.azure.com"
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

run "tls13" {
  command = plan
  variables {
    ssl_min_protocol_version = "TLSv1.3"
  }
}

run "no_high_availability" {
  command = plan
  variables {
    high_availability_mode = null
  }
}
"""

pytestmark = pytest.mark.skipif(shutil.which("terraform") is None, reason="terraform is not installed")


def planned(message):
    """{resource type: [planned values]} from one test_plan message."""
    found = {}
    for change in message["test_plan"]["resource_changes"]:
        if change["mode"] == "managed" and change["change"]["after"] is not None:
            found.setdefault(change["type"], []).append(change["change"]["after"])
    return found


@pytest.fixture(scope="module")
def plans(tmp_path_factory):
    """{run name: {resource type: [planned values]}}."""
    copy = tmp_path_factory.mktemp("pg") / "postgresql-flexible-server"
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
            found[message["@testrun"]] = planned(message)
    assert sorted(found) == ["defaults", "no_high_availability", "tls13"]
    return found


def server(plans, run="defaults"):
    servers = plans[run]["azurerm_postgresql_flexible_server"]
    assert len(servers) == 1, "expected exactly one server"
    return servers[0]


def parameters(plans, run="defaults"):
    return {c["name"]: c["value"] for c in plans[run].get("azurerm_postgresql_flexible_server_configuration", [])}


def test_pg_std_001_public_access_off_and_no_firewall_rules(plans):
    assert server(plans)["public_network_access_enabled"] is False
    assert "azurerm_postgresql_flexible_server_firewall_rule" not in plans["defaults"]


def test_pg_std_003_secure_transport_and_tls_floor(plans):
    assert parameters(plans)["require_secure_transport"] == "on"
    assert parameters(plans)["ssl_min_protocol_version"] == "TLSv1.2"
    assert parameters(plans, "tls13")["ssl_min_protocol_version"] == "TLSv1.3"
    assert parameters(plans, "tls13")["require_secure_transport"] == "on"


def test_pg_std_004_entra_only_and_password_off(plans):
    authentication = server(plans)["authentication"][0]
    assert authentication["active_directory_auth_enabled"] is True
    assert authentication["password_auth_enabled"] is False
    assert not server(plans).get("administrator_login")
    assert len(plans["defaults"]["azurerm_postgresql_flexible_server_active_directory_administrator"]) == 1


def test_pg_std_005_zone_redundant_high_availability_on_general_purpose(plans):
    assert server(plans)["sku_name"].startswith(("GP_", "MO_"))
    assert server(plans)["high_availability"][0]["mode"] == "ZoneRedundant"
    # Switching it off is an input the module allows, for non-production only.
    assert not server(plans, "no_high_availability").get("high_availability")


def test_pg_std_008_server_tagged(plans):
    tags = server(plans).get("tags") or {}
    assert all(str(tags.get(k, "")).strip() for k in ("cost_centre", "owner", "environment", "data_classification")), tags


def test_pg_std_012_no_firewall_rules(plans):
    for run in plans:
        assert "azurerm_postgresql_flexible_server_firewall_rule" not in plans[run]


def test_pg_std_013_minimum_tls_version_is_1_2_or_later(plans):
    for run in plans:
        assert parameters(plans, run)["ssl_min_protocol_version"] in ("TLSv1.2", "TLSv1.3")


def test_pg_std_014_password_authentication_is_off(plans):
    for run in plans:
        assert server(plans, run)["authentication"][0]["password_auth_enabled"] is False
