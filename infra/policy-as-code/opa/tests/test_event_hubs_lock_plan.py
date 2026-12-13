"""EH-STD-009 and EH-STD-011 proofs that the module's own tests cannot give.

The Azure Verified Module does not output its management lock, so a
terraform test cannot see it. These tests run `opa eval` on a plan shaped like
the module's real plan. The addresses come from Azure/avm-res-eventhub-namespace/azurerm
0.2.0 (main.tf): the lock is `azurerm_management_lock.this[0]` and the namespace
is `azurerm_eventhub_namespace.this[0]`, both inside the module call named
`namespace` in infra/terraform/modules/integration/event-hubs/main.tf.

The plan is built by hand, not read from Terraform. A saved plan from a real
subscription is still the stronger evidence.
"""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
POLICY = ROOT.parent
QUERY = "data.eventhubs.guardrails.deny"

pytestmark = pytest.mark.skipif(shutil.which("opa") is None, reason="opa is not installed")

# The module on its own, and the module called from an environment.
PREFIXES = ["module.namespace", "module.eh.module.namespace"]

TAGS = {"cost_centre": "shared", "owner": "team", "environment": "test", "data_classification": "internal"}


def plan(prefix, with_lock=True, lock_level="CanNotDelete"):
    namespace = {
        "address": f"{prefix}.azurerm_eventhub_namespace.this[0]",
        "module_address": prefix,
        "mode": "managed",
        "type": "azurerm_eventhub_namespace",
        "change": {
            "actions": ["create"],
            "after": {
                "public_network_access_enabled": False,
                "local_authentication_enabled": False,
                "minimum_tls_version": "1.2",
                "network_rulesets": [{"default_action": "Allow", "public_network_access_enabled": False}],
                "tags": TAGS,
            },
            "after_unknown": {"id": True},
        },
    }
    resources = [namespace]
    if with_lock:
        resources.append({
            "address": f"{prefix}.azurerm_management_lock.this[0]",
            "module_address": prefix,
            "mode": "managed",
            "type": "azurerm_management_lock",
            "change": {
                "actions": ["create"],
                "after": {"lock_level": lock_level, "name": "lock-evhns-example"},
                "after_unknown": {"id": True, "scope": True},
            },
        })
    return {"resource_changes": resources}


def denials(tmp_path, data, prefix_of_message="EH-STD-009"):
    path = tmp_path / "plan.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    out = subprocess.run(
        ["opa", "eval", "--format", "json", "--input", str(path), "--data", str(POLICY / "opa"), QUERY],
        check=True, capture_output=True, text=True,
    )
    value = json.loads(out.stdout)["result"][0]["expressions"][0]["value"]
    return [m for m in value if m.startswith(prefix_of_message)]


@pytest.mark.parametrize("prefix", PREFIXES)
def test_eh_std_009_new_namespace_needs_resolved_lock_scope(tmp_path, prefix):
    data = plan(prefix)
    assert len(denials(tmp_path, data)) == 1
    namespace, lock = data["resource_changes"]
    namespace["change"]["after"]["id"] = "/example/namespace"
    namespace["change"]["after_unknown"] = {}
    lock["change"]["after"]["scope"] = "/example/namespace"
    lock["change"]["after_unknown"] = {}
    assert denials(tmp_path, data) == []


@pytest.mark.parametrize("prefix", PREFIXES)
def test_eh_std_009_plan_without_a_lock_is_denied(tmp_path, prefix):
    # What the plan looks like if `lock = var.lock` is removed or lock = null.
    result = denials(tmp_path, plan(prefix, with_lock=False))
    assert len(result) == 1
    assert f"{prefix}.azurerm_eventhub_namespace.this[0]" in result[0]


def test_eh_std_009_plan_with_a_read_only_lock_is_denied(tmp_path):
    assert len(denials(tmp_path, plan(PREFIXES[0], lock_level="ReadOnly"))) == 1


def test_eh_std_009_module_passes_the_lock_to_the_microsoft_module():
    # Ties the fixture to the code: the address above exists only if main.tf
    # passes the lock input on.
    text = (ROOT.parents[1] / "terraform/modules/integration/event-hubs/main.tf").read_text(encoding="utf-8")
    code = "\n".join(re.sub(r"(#|//).*$", "", line) for line in text.splitlines())
    block = re.search(r'^module\s+"namespace"\s*\{(.*?)^\}', code, re.S | re.M)
    assert block, 'main.tf has no module "namespace" block'
    assert re.search(r"^\s*lock\s*=\s*var\.lock\s*$", block.group(1), re.M)
