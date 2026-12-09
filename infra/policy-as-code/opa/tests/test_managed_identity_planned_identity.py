"""Managed identity requirement proofs that the module's own tests cannot give.

Behaviour under test: infra/terraform/modules/security/managed-identity. A
terraform test cannot see the order in which Terraform creates resources, so
this file runs `terraform graph` on a copy of the module and reads the
dependencies. It also copies the module to a temporary folder, adds plan runs
with a mock provider and no assertions, runs `terraform test -json -verbose` and
reads the planned resources. No Azure call is made. `terraform init` downloads
the provider, so it needs the network.

It is skipped when Terraform is not installed. A skip proves nothing.
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
MODULE = ROOT / "infra/terraform/modules/security/managed-identity"

SCENARIOS = """
mock_provider "azurerm" {}

variables {
  name                = "id-example-test-001"
  resource_group_name = "rg-example-test-example-region-001"
  location            = "example-region"
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
  federated_credentials = [
    { name = "fic-example-001", issuer = "https://issuer.example.test", subject = "repo:example/a:environment:test" },
    { name = "fic-example-002", issuer = "https://issuer.example.test", subject = "repo:example/b:environment:test" },
  ]
}

run "defaults" {
  command = plan
}

run "no_lock" {
  command = plan
  variables {
    lock = null
  }
}
"""

pytestmark = pytest.mark.skipif(shutil.which("terraform") is None, reason="terraform is not installed")


@pytest.fixture(scope="module")
def module_copy(tmp_path_factory):
    """A copy of the module, initialised, with the plan scenarios added."""
    copy = tmp_path_factory.mktemp("mi") / "managed-identity"
    shutil.copytree(MODULE, copy, ignore=shutil.ignore_patterns(".terraform", ".terraform.lock.hcl"))
    (copy / "tests/planned.tftest.hcl").write_text(SCENARIOS)
    env = {k: v for k, v in os.environ.items() if k != "TF_DATA_DIR" and not k.startswith("TF_CLI_ARGS")}

    def terraform(*args):
        return subprocess.run(["terraform", f"-chdir={copy}", *args], env=env, capture_output=True, text=True, timeout=600)

    init = terraform("init", "-backend=false", "-input=false", "-no-color")
    assert init.returncode == 0, init.stdout + init.stderr
    return terraform


@pytest.fixture(scope="module")
def edges(module_copy):
    """{resource: {resources it depends on}} from `terraform graph`."""
    done = module_copy("graph")
    assert done.returncode == 0, done.stderr
    found = {}
    for source, target in re.findall(r'"([^"]+)" -> "([^"]+)"', done.stdout):
        found.setdefault(source, set()).add(target)
    return found


def test_mi_std_014_lock_is_made_after_the_credentials_and_removed_before_them(edges):
    assert "azurerm_federated_identity_credential.slot_20" in edges["azurerm_management_lock.this"]


def test_mi_std_018_credentials_are_created_one_at_a_time(edges):
    slot = "azurerm_federated_identity_credential.slot_{:02d}"
    assert "azurerm_user_assigned_identity.this" in edges[slot.format(1)]
    for position in range(2, 21):
        assert slot.format(position - 1) in edges[slot.format(position)], position


@pytest.fixture(scope="module")
def planned(module_copy):
    """{run name: {resource address: planned values}} from `terraform test -json -verbose`."""
    done = module_copy("test", "-json", "-verbose", "-filter=tests/planned.tftest.hcl")
    assert done.returncode == 0, done.stderr or done.stdout[-2000:]
    found = {}
    for line in done.stdout.splitlines():
        message = json.loads(line)
        if message["type"] == "test_plan":
            found[message["@testrun"]] = {
                c["address"]: c["change"]["after"] for c in message["test_plan"]["resource_changes"] if c["mode"] == "managed"
            }
    assert sorted(found) == ["defaults", "no_lock"]
    return found


def test_mi_std_019_identity_tagged(planned):
    tags = planned["defaults"]["azurerm_user_assigned_identity.this"]["tags"]
    assert all(str(tags.get(k, "")).strip() for k in ("cost_centre", "owner", "environment", "data_classification")), tags


def test_mi_std_005_audience_is_fixed_on_every_credential(planned):
    credentials = {a: v for a, v in planned["defaults"].items() if "federated_identity_credential" in a}
    assert sorted(credentials) == [
        "azurerm_federated_identity_credential.slot_01[0]",
        "azurerm_federated_identity_credential.slot_02[0]",
    ]
    assert all(v["audience"] == ["api://AzureADTokenExchange"] for v in credentials.values())


def test_mi_std_014_lock_is_can_not_delete_on_the_identity_unless_turned_off(planned):
    assert planned["defaults"]["azurerm_management_lock.this[0]"]["lock_level"] == "CanNotDelete"
    assert "azurerm_management_lock.this[0]" not in planned["no_lock"]


def test_mi_std_002_module_creates_no_role_assignment(planned):
    types = {a.split(".")[0] for a in planned["defaults"]}
    assert types == {"azurerm_user_assigned_identity", "azurerm_federated_identity_credential", "azurerm_management_lock"}
