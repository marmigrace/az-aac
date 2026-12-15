"""Kit contracts with synthetic Terraform JSON. Never invoke Azure or apply a plan."""

import json
import subprocess
from pathlib import Path

import pytest

KIT = Path(__file__).resolve().parent.parent
ROOT = KIT.parents[2]
INPUT = ROOT / "overlay/synthetic/generated/terraform.tfvars.json"
SETUP = '''
set -eu
location=$1
shift
KIT=$1
unset HUB_SPOKE_TFVARS
code=eus
suffix=001
source "$KIT/hub-spoke-platform/service.sh"
RG_NAME=$SVC_RG
NSG_ID="/subscriptions/test/resourceGroups/$SVC_RG/providers/Microsoft.Network/networkSecurityGroups/$NSG_NAME"
'''


def shell(script, *args):
    location = json.loads(INPUT.read_text())["location"]
    return subprocess.run(["bash", "-c", SETUP + script, "test", location, KIT, *args],
                          capture_output=True, text=True, check=False)


def test_default_keeps_subnets_and_fixed_variables():
    run = shell('''
svc_vars
[[ ${VARS[0]} == "-var-file=$KIT/hub-spoke-platform/hub-spoke-platform.tfvars.json" ]]
[[ ${VARS[4]} == *"vnet-aactest-hub-test-eus-001"* ]]
[[ ${VARS[6]} == *"vnet-aactest-spoke2-test-eus-001"* ]]
[[ $SVC_PLAN_TYPES == *virtualNetworks/subnets* ]]
''')
    assert run.returncode == 0, run.stderr


def test_generated_inputs_supply_names_and_drift_without_overrides():
    run = shell('''
svc_vars "$2"
[[ ${#VARS[@]} == 1 && ${VARS[0]} == "-var-file=$2" ]]
[[ $SVC_PLAN_TYPES != *virtualNetworks/subnets* ]]
printf '%s\\n' "$HUB_NAME" "${SPOKE_NAMES[@]}"
az() { printf '%s\\n' "$*"; }
svc_drift_change
''', INPUT)
    assert run.returncode == 0, run.stderr
    hub, first, second, drift = run.stdout.splitlines()
    inputs = json.loads(INPUT.read_text())
    assert hub == inputs["hub"]["name"]
    assert [first, second] == [inputs["spokes"][key]["name"] for key in sorted(inputs["spokes"])]
    assert f"--vnet-name {hub} --name peer-{hub}-to-{first} " in drift


def plan(inputs):
    hub = inputs["hub"]["name"]
    spokes = [item["name"] for item in inputs["spokes"].values()]
    changes = []

    def add(kind, name, **attrs):
        changes.append({"type": kind, "mode": "managed",
                        "change": {"actions": ["create"], "after": {"name": name, **attrs}}})

    for name in [hub, *spokes]:
        add("azapi_resource", name, type="Microsoft.Network/virtualNetworks@2024-07-01")
    for name in spokes:
        for source, dest in ((hub, name), (name, hub)):
            add("azurerm_virtual_network_peering", f"peer-{source}-to-{dest}")
    return {"resource_changes": changes}


def test_plan_names_and_types(tmp_path):
    data = plan(json.loads(INPUT.read_text()))
    path = tmp_path / "plan.json"

    def check():
        path.write_text(json.dumps(data))
        return shell('svc_vars "$2"\nsvc_check_overlay_plan "$3"', INPUT, path).returncode

    assert check() == 0
    for resource in data["resource_changes"]:
        after = resource["change"]["after"]
        original = after["name"]
        after["name"] = "mismatched"
        assert check() != 0
        after["name"] = original
    path.write_text(json.dumps(data) * 2)
    assert shell('svc_vars "$2"\nsvc_check_overlay_plan "$3"', INPUT, path).returncode != 0
    data["resource_changes"][-1]["change"]["actions"] = ["update"]
    assert check() != 0
    data["resource_changes"].pop()
    assert check() != 0


def test_input_errors_stop_before_cloud_access(tmp_path):
    path = tmp_path / "overlay inputs.tfvars.json"
    for bad in ({"spokes": {}}, {"subscription_id": "unexpected"}, {"peering_allow_forwarded_traffic": True}):
        path.write_text(json.dumps(json.loads(INPUT.read_text()) | bad))
        assert shell('svc_vars "$2"', path).returncode != 0


def test_live_loader_requires_kit_group_region_and_existing_drift_key(tmp_path):
    path = tmp_path / "scope.tfvars.json"
    data = json.loads(INPUT.read_text())

    def load():
        path.write_text(json.dumps(data))
        return shell('''
HUB_SPOKE_TFVARS=$2
source "$KIT/hub-spoke-platform/service.sh"
record() { :; }
svc_check_prerequisites
svc_vars
[[ ${VARS[0]} == "-var-file=$2" && $HUB_NAME == "$(jq -r .hub.name "$2")" ]]
''', path).returncode

    assert load() != 0
    for network in [data["hub"], *data["spokes"].values()]:
        network["resource_group_name"] = "rg-aactest-hubspoke-test-eus-001"
    assert load() != 0
    data["spokes"] = {"spoke1": data["spokes"]["spoke-a"]}
    assert load() != 0
    data["hub"]["subnets"] = {"app": {"name": "example", "address_prefixes": ["192.0.2.0/27"]}}
    kit_nsg = ("/subscriptions/test/resourceGroups/rg-aactest-hubspoke-test-eus-001/"
               "providers/Microsoft.Network/networkSecurityGroups/nsg-aactest-hubspoke-test-eus-001")
    subnet = data["hub"]["subnets"]["app"]
    subnet["network_security_group_id"] = kit_nsg
    assert load() == 0
    subnet["route_table_id"] = "outside"
    assert load() != 0
    del subnet["route_table_id"]
    subnet["network_security_group_id"] = kit_nsg.replace("/test/", "/other/")
    assert load() != 0
    subnet["network_security_group_id"] = "outside"
    assert load() != 0
    subnet["network_security_group_id"] = kit_nsg
    run = shell('svc_vars "$2"\n[[ $SVC_PLAN_TYPES == *virtualNetworks/subnets* ]]', path)
    assert run.returncode == 0
    data["location"] = "different"
    assert load() != 0


@pytest.mark.parametrize("invalid", ["object", "raw-arm-type", "prefixed-arm-type", "fake-peering"])
def test_reject_malformed_plan_inventory(tmp_path, invalid):
    data = plan(json.loads(INPUT.read_text()))
    changes = data["resource_changes"]
    if invalid == "object":
        data["resource_changes"] = dict(enumerate(changes))
    elif invalid == "fake-peering":
        changes[-1]["type"] = "azapi_resource"
        changes[-1]["change"]["after"]["type"] = "azurerm_virtual_network_peering"
    else:
        prefix = "azapi_resource:" if invalid == "prefixed-arm-type" else ""
        changes[0]["type"] = prefix + "Microsoft.Network/virtualNetworks"
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(data))
    assert shell('svc_vars "$2"\nsvc_check_overlay_plan "$3"', INPUT, path).returncode != 0
