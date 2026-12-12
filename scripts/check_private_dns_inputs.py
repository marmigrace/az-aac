"""Exercise the Private DNS module's input rules without a backend or provider.

Run from the repository root with python3 scripts/check_private_dns_inputs.py.
Only variables.tf is copied. Generate plan cases from literal inputs here so
edits to the module's provider tests cannot change what this check executes.
"""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VARIABLES = ROOT / "infra/terraform/modules/networking/private-dns-zone/variables.tf"
GROUP = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test"
NETWORK = GROUP + "/providers/Microsoft.Network/virtualNetworks/vnet-example"
TAGS = {"cost_centre": "shared", "owner": "network", "environment": "test", "data_classification": "internal"}
DEFAULTS = {"name": "privatelink.blob.core.windows.net", "resource_group_name": "rg-example-test", "tags": TAGS}


def input_cases():
    """Two valid plans and rejections, each with a single invalid input."""
    duplicate = {"first": NETWORK, "second": NETWORK.replace("vnet-example", "VNET-EXAMPLE")}
    invalid = {
        "public_service_domain": ("name", "blob.core.windows.net"),
        "empty_dns_label": ("name", "privatelink..core.windows.net"),
        "group_id": ("resource_group_name", GROUP),
        "duplicate_network": ("virtual_network_links", duplicate),
        "subnet": ("virtual_network_links", {"client": NETWORK + "/subnets/data"}),
        "bad_link_name": ("virtual_network_links", {"invalid name": NETWORK}),
        "null_id": ("virtual_network_links", {"client": None}),
        "missing_tag": ("tags", {key: value for key, value in TAGS.items() if key != "owner"}),
        "blank_tag": ("tags", {**TAGS, "owner": " "}),
    }
    inputs = "\n".join(f"  {key} = {json.dumps(value)}" for key, value in DEFAULTS.items())
    links = {"first": NETWORK + "-a", "second": NETWORK + "-b"}
    yield f"variables {{\n{inputs}\n}}"
    yield 'run "zone_only" { command = plan }'
    yield f'''run "two_networks" {{
  command = plan
  variables {{ virtual_network_links = {json.dumps(links)} }}
}}'''
    for case, (variable, value) in invalid.items():
        yield f'''run "reject_{case}" {{
  command = plan
  variables {{ {variable} = {json.dumps(value)} }}
  expect_failures = [var.{variable}]
}}'''


def main():
    terraform = shutil.which("terraform")
    if not terraform:
        raise SystemExit("The Private DNS input check needs Terraform on PATH.")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        (root / "variables.tf").write_bytes(VARIABLES.read_bytes())
        (root / "inputs.tftest.hcl").write_text("\n\n".join(input_cases()) + "\n", encoding="utf-8")
        # No init, inherited Terraform arguments, cached providers or credentials.
        config = root / "offline.tfrc"
        config.write_text("", encoding="utf-8")
        env = {key: value for key, value in os.environ.items() if key in ("PATH", "SystemRoot", "TEMP", "TMP")}
        env.update(HOME=directory, CHECKPOINT_DISABLE="1", TF_CLI_CONFIG_FILE=str(config))
        for command in ("validate", "test"):
            result = subprocess.run([terraform, command, "-no-color"], cwd=root, env=env)
            if result.returncode:
                return result.returncode
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
