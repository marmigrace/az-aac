import sys
from pathlib import Path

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
