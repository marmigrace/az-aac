"""Exercise candidate mappings against synthetic GET responses. Never call Azure."""

import copy
import sys
from pathlib import Path

import pytest
import yaml

DIRECTORY = Path(__file__).resolve().parent
ROOT = DIRECTORY.parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
import check_as_built as check  # noqa: E402


TAGS = dict(owner="team", cost_centre="shared", environment="test", data_classification="public")
IDENTITY = {"type": "UserAssigned"}
# Independent response shapes from the pinned REST references in each mapping.
# Values here are illustrative and contain neither a subscription nor a real asset.
FIXTURES = {
    "virtual-machines": ("id", "2025-04-01", {
        "tags": TAGS,
        "identity": IDENTITY,
        "properties": {
            "securityProfile": {
                "encryptionAtHost": True,
                "securityType": "TrustedLaunch",
                "uefiSettings": {"secureBootEnabled": True, "vTpmEnabled": True},
            },
            "osProfile": {"linuxConfiguration": {"disablePasswordAuthentication": True}},
            "storageProfile": {"imageReference": {
                "publisher": "Canonical", "offer": "0001-com-ubuntu-server-jammy", "sku": "22_04-lts-gen2",
            }},
        },
    }),
    "vm-scale-sets": ("id", "2025-04-01", {
        "tags": TAGS,
        "identity": IDENTITY,
        "properties": {
            "orchestrationMode": "Flexible",
            "platformFaultDomainCount": 1,
            "zoneBalance": True,
            "upgradePolicy": {"mode": "Manual"},
            "virtualMachineProfile": {
                "securityProfile": {"encryptionAtHost": True},
                "extensionProfile": {"extensions": [{"properties": {
                    "publisher": "Microsoft.ManagedServices",
                    "type": "ApplicationHealthLinux",
                    "settings": {"protocol": "http", "port": 8080, "requestPath": "/health"},
                }}]},
            },
        },
    }),
    "container-instances": ("id", "2023-05-01", {
        "tags": TAGS,
        "identity": IDENTITY,
        "properties": {
            "ipAddress": {"type": "Private", "ports": [{"port": 443, "protocol": "TCP"}]},
            "containers": [{"properties": {"resources": {"requests": {"cpu": 1, "memoryInGB": 1.5}}}}],
            "restartPolicy": "Never",
            "osType": "Linux",
        },
    }),
    "backup": ("policy_id", "2025-02-01", {
        "properties": {
            "backupManagementType": "AzureIaasVM",
            "policyType": "V2",
            "schedulePolicy": {"schedulePolicyType": "SimpleSchedulePolicyV2", "scheduleRunFrequency": "Daily"},
            "timeZone": "UTC",
            "instantRpRetentionRangeInDays": 2,
            "retentionPolicy": {"dailySchedule": {"retentionDuration": {"durationType": "Days"}}},
        },
    }),
}


def evaluate(slug, response):
    """Verify the same contract used by the repository's read-only command."""
    output, version, _ = FIXTURES[slug]
    spec = yaml.safe_load((DIRECTORY / f"{slug}.yaml").read_text())
    assert spec["standard"] == f"architecture/standards/{slug}.yaml"
    standard = yaml.safe_load((ROOT / spec["standard"]).read_text())
    outputs = (ROOT / "infra/terraform/examples" / slug / "outputs.tf").read_text()
    assert spec["resource_output"] == output and f'output "{output}"' in outputs
    assert not check.uncovered(spec, standard)
    checked = {row["requirement"] for row in spec["checks"]}
    assert checked == set(spec["notes"])
    assert checked.isdisjoint(spec["not_checked"])
    calls = []

    def synthetic_get(path, api_version):
        calls.append((path, api_version))
        return response

    result = check.results(check.fill(spec, "/synthetic"), standard, synthetic_get)
    assert calls == [("", version)]
    assert set(result) == {row["id"] for row in standard["requirements"]}
    for rid in spec["not_checked"]:
        assert result[rid].startswith("not checked as built:")
    check.safe(str(result))
    return {rid: result[rid] for rid in checked}


@pytest.mark.parametrize("slug", FIXTURES)
def test_expected_shape_qualifies_each_result(slug):
    outcomes = evaluate(slug, FIXTURES[slug][2])
    assert outcomes and all(value.startswith("passed (") for value in outcomes.values())


def leaves(node, path=()):
    if isinstance(node, (dict, list)):
        for key, value in (node.items() if isinstance(node, dict) else enumerate(node)):
            yield from leaves(value, (*path, key))
    else:
        yield path


CASES = [(slug, path) for slug, (_, _, body) in FIXTURES.items() for path in leaves(body)]


@pytest.mark.parametrize("slug,path", CASES, ids=[f"{s}-{'.'.join(map(str, p))}" for s, p in CASES])
@pytest.mark.parametrize("operation", ["remove", "change"])
def test_one_missing_or_wrong_field_fails(slug, path, operation):
    response = copy.deepcopy(FIXTURES[slug][2])
    parent = response
    for key in path[:-1]:
        parent = parent[key]
    if operation == "remove":
        del parent[path[-1]]
    else:
        parent[path[-1]] = "" if path[0] == "tags" else "unexpected"
    failures = [rid for rid, state in evaluate(slug, response).items() if state.startswith("failed:")]
    assert len(failures) == 1, (path, failures)


@pytest.mark.parametrize("ports", [[], [{"port": 443, "protocol": "TCP"}, {"port": 80, "protocol": "TCP"}]])
def test_group_requires_only_private_443(ports):
    response = copy.deepcopy(FIXTURES["container-instances"][2])
    response["properties"]["ipAddress"]["ports"] = ports
    assert evaluate("container-instances", response)["ACI-STD-004"].startswith("failed:")
