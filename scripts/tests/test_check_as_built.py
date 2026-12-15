import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import check_as_built as check  # noqa: E402

NAMESPACE = {
    "sku": {"name": "Standard"},
    "tags": {"owner": "b", "cost_centre": "a"},
    "properties": {"publicNetworkAccess": "Disabled", "disableLocalAuth": True},
}
LOCKS = {"value": [{"properties": {"level": "ReadOnly"}}, {"properties": {"level": "CanNotDelete"}}]}


def test_equals_in_and_paths():
    assert check.holds({"path": "properties.publicNetworkAccess", "equals": "Disabled"}, NAMESPACE) is True
    assert check.holds({"path": "properties.disableLocalAuth", "equals": False}, NAMESPACE) is False
    assert check.holds({"path": "sku.name", "in": ["Standard", "Premium"]}, NAMESPACE) is True
    assert check.holds({"path": "properties.missing", "equals": "x"}, NAMESPACE) is False


def test_tags_and_any():
    assert check.holds({"path": "tags", "keys_not_empty": ["owner", "cost_centre"]}, NAMESPACE) is True
    assert check.holds({"path": "tags", "keys_not_empty": ["owner", "environment"]}, NAMESPACE) is False
    lock = {"path": "value", "any": {"path": "properties.level", "equals": "CanNotDelete"}}
    assert check.holds(lock, LOCKS) is True
    assert check.holds(lock, {"value": []}) is False


def test_every_needs_each_item_to_match_and_at_least_one_item():
    peerings = {"value": [{"properties": {"peeringState": "Connected"}}, {"properties": {"peeringState": "Connected"}}]}
    rule = {"path": "value", "every": {"path": "properties.peeringState", "equals": "Connected"}}
    assert check.holds(rule, peerings) is True
    peerings["value"][1]["properties"]["peeringState"] = "Disconnected"
    assert check.holds(rule, peerings) is False
    assert "not every item in value" in check.explain(rule, peerings)
    assert check.holds(rule, {"value": []}) is False
    assert check.holds(rule, {"value": "none"}) is False


def test_all_and_starts_with():
    lock = {"id": "/x/ns/providers/Microsoft.Authorization/locks/a", "properties": {"level": "CanNotDelete"}}
    own = {"all": [{"path": "properties.level", "equals": "CanNotDelete"},
                   {"path": "id", "starts_with": "/x/ns/providers/"}]}
    assert check.holds(own, lock) is True
    assert check.holds(own, {**lock, "id": "/X/NS/providers/microsoft.authorization/locks/a"}) is True
    assert check.holds(own, {**lock, "id": "/x/providers/Microsoft.Authorization/locks/a"}) is False


def test_resource_placeholder_is_filled_in():
    assert check.fill({"a": ["{resource}/p"], "b": 1}, "/r") == {"a": ["/r/p"], "b": 1}


SPEC = {
    "checks": [
        {"requirement": "X-STD-001", "read": "", "path": "properties.publicNetworkAccess", "equals": "Disabled"},
        {"requirement": "X-STD-001", "read": "/rules", "path": "properties.defaultAction", "equals": "Deny"},
        {"requirement": "X-STD-002", "read": "/locks", "path": "value", "any": {"path": "properties.level", "equals": "CanNotDelete"}},
    ],
    "not_checked": {"X-STD-003": "Plan-time control, proved by the policy step"},
}
STANDARD = {"musts": [{"id": f"X-STD-00{n}"} for n in (1, 2, 3, 4)]}


def test_results_per_requirement():
    pages = {"": NAMESPACE, "/rules": {"properties": {"defaultAction": "Allow"}}, "/locks": LOCKS}
    found = check.results(SPEC, STANDARD, lambda read, version: pages[read])
    assert found == {
        "X-STD-001": "failed: properties.defaultAction is Allow, expected Deny",
        "X-STD-002": "passed",
        "X-STD-003": "not checked as built: Plan-time control, proved by the policy step",
        "X-STD-004": "not checked as built: no check written",
    }


def test_note_qualifies_a_pass():
    spec = {**SPEC, "notes": {"X-STD-002": "namespace only"}}
    pages = {"": NAMESPACE, "/rules": {"properties": {"defaultAction": "Deny"}}, "/locks": LOCKS}
    found = check.results(spec, STANDARD, lambda read, version: pages[read])
    assert found["X-STD-001"] == "passed"
    assert found["X-STD-002"] == "passed (namespace only)"


def test_evidence_never_holds_an_azure_id():
    try:
        check.safe("built /subscriptions/abc/resourceGroups/x")
    except ValueError:
        return
    raise AssertionError("an Azure ID got through")


def test_spec_must_cover_every_requirement():
    assert check.uncovered(SPEC, STANDARD) == ["X-STD-004"]


GROUP = "/subscriptions/s/resourceGroups/rg"
ZONE = f"{GROUP}/providers/Microsoft.Network/privateDnsZones/privatelink.example.net"
RESOURCE = f"{GROUP}/providers/Microsoft.X/things/t"
ENDPOINT = f"{GROUP}/providers/Microsoft.Network/privateEndpoints/pep-t"
NIC = f"{GROUP}/providers/Microsoft.Network/networkInterfaces/nic"
DNS_SPEC = {
    "api_version": "1",
    "checks": [
        {
            "requirement": "X-STD-002",
            "read": "/pec",
            "path": "value",
            "private_dns": {"zone": "{group}/providers/Microsoft.Network/privateDnsZones/privatelink.example.net", "records": ["{name}", "{name}.data"]},
        }
    ],
}
CONNECTION = {
    "value": [
        {
            "properties": {
                "privateLinkServiceConnectionState": {"status": "Approved"},
                "privateEndpoint": {"id": ENDPOINT},
            }
        }
    ]
}


def dns_pages(first="10.0.0.4", second="10.0.0.5"):
    return {
        "/pec": deepcopy(CONNECTION),
        ENDPOINT: {"id": ENDPOINT, "properties": {
            "networkInterfaces": [{"id": NIC}],
            "privateLinkServiceConnections": [{"properties": {"privateLinkServiceId": RESOURCE}}],
        }},
        NIC: {
            "id": NIC,
            "properties": {
                "privateEndpoint": {"id": ENDPOINT},
                "ipConfigurations": [
                    {"properties": {
                        "privateIPAddress": ip,
                        "privateLinkConnectionProperties": {"fqdns": [hostname]},
                    }}
                    for ip, hostname in (("10.0.0.4", "t.example.net"), ("10.0.0.5", "t.data.example.net"))
                ]
            }
        },
        f"{ZONE}/A/t": {"properties": {"aRecords": [{"ipv4Address": first}]}},
        f"{ZONE}/A/t.data": {"properties": {"aRecords": [{"ipv4Address": second}]}},
    }


def run_dns(pages):
    spec = check.fill(DNS_SPEC, RESOURCE)
    standard = {"musts": [{"id": "X-STD-002"}]}
    return check.results(spec, standard, lambda read, version: pages[read], resource=RESOURCE)["X-STD-002"]


def test_dns_record_must_match_the_endpoint_address():
    assert run_dns(dns_pages()) == "passed"
    assert run_dns(dns_pages(first="10.9.9.9")) == (
        "failed: private DNS record t does not match the private endpoint's addresses for that name"
    )


def test_dns_record_must_exist_with_an_address():
    pages = dns_pages()
    pages[f"{ZONE}/A/t.data"] = {"properties": {"aRecords": []}}
    assert run_dns(pages) == "failed: private DNS record t.data has no address"


def test_dns_needs_an_approved_endpoint():
    pages = dns_pages()
    pages["/pec"] = {"value": []}
    assert run_dns(pages) == "failed: no approved private endpoint connection"


@pytest.mark.parametrize("first,second", [("10.0.0.5", "10.0.0.4"), ("10.0.0.4", "10.0.0.4")])
def test_dns_records_must_match_their_own_hostnames(first, second):
    assert run_dns(dns_pages(first, second)).startswith("failed:")


@pytest.mark.parametrize("arm_path", [ENDPOINT, NIC, f"{ZONE}/A/t"])
def test_dns_rejects_a_missing_arm_field_without_raising(arm_path):
    pages = dns_pages()
    pages[arm_path] = {}
    assert run_dns(pages).startswith("failed:")


@pytest.mark.parametrize("foreign", [ENDPOINT.replace("/rg/", "/other/"), ENDPOINT + "-other"])
def test_dns_rejects_an_endpoint_other_than_the_kit_endpoint_before_reading_it(foreign):
    pages = dns_pages()
    pages["/pec"]["value"][0]["properties"]["privateEndpoint"]["id"] = foreign
    assert run_dns(pages).startswith("failed:")


def test_dns_rejects_an_endpoint_linked_to_another_service():
    pages = dns_pages()
    links = pages[ENDPOINT]["properties"]["privateLinkServiceConnections"]
    links[0]["properties"]["privateLinkServiceId"] = RESOURCE + "-other"
    assert run_dns(pages) == "failed: the private endpoint does not target the deployed resource"


def test_dns_rejects_a_network_interface_from_another_group_before_reading_it():
    pages = dns_pages()
    pages[ENDPOINT]["properties"]["networkInterfaces"][0]["id"] = NIC.replace("/rg/", "/other/")
    assert run_dns(pages).startswith("failed: private endpoint network interface is outside")


def test_dns_record_needs_every_address_for_its_hostname():
    pages = dns_pages()
    configs = pages[NIC]["properties"]["ipConfigurations"]
    configs.append({"properties": {
        "privateIPAddress": "10.0.0.6",
        "privateLinkConnectionProperties": {"fqdns": ["t.example.net"]},
    }})
    assert run_dns(pages).startswith("failed:")
    pages[f"{ZONE}/A/t"]["properties"]["aRecords"].append({"ipv4Address": "10.0.0.6"})
    assert run_dns(pages) == "passed"


def test_as_built_reports_failed_arm_reads_without_raw_diagnostics(monkeypatch, capsys, tmp_path):
    def stub(command, cwd=None):
        if command[0] == "terraform":
            return json.dumps({"id": {"value": RESOURCE}})
        if command[0] == "git":
            return "test"
        assert command[:4] == ["az", "rest", "--method", "get"]
        raise SystemExit(f"unavailable at {RESOURCE}")

    monkeypatch.setattr(sys, "argv", ["check_as_built.py", "event-hubs", "--terraform-dir", str(tmp_path)])
    monkeypatch.setattr(check, "run", stub)
    assert check.main() == 1
    output = capsys.readouterr().out
    assert "EH-STD-002 | failed: Azure did not return a readable document" in output
    assert RESOURCE not in output
