package servicebus.guardrails

import rego.v1

endpoint(after, unknown) := changed("azurerm_private_endpoint", after, unknown)

eh_connection := [{"subresource_names": ["namespace"]}]

test_namespace_tags_missing_blank_or_unknown if {
	every tags in [
		object.remove(good_tags, ["owner"]),
		object.union(good_tags, {"owner": ""}),
		object.union(good_tags, {"owner": " \t"}),
		object.union(good_tags, {"owner": null}),
	] {
		after := json.patch(good_namespace, [{"op": "replace", "path": "/tags", "value": tags}])
		count(denials("GR-003", [namespace(after)])) == 1
	}
	count(denials("GR-003", [namespace(object.remove(good_namespace, ["tags"]))])) == 4
	hidden := changed("azurerm_servicebus_namespace", good_namespace, {"tags": {"owner": true}})
	count(denials("GR-003", [hidden])) == 1
	count(denials("GR-003", [changed("azurerm_servicebus_namespace", good_namespace, {"tags": true})])) == 4
}

test_service_bus_private_endpoint_needs_tags if {
	count(denials("GR-003", [endpoint({"private_service_connection": eh_connection}, {})])) == 4
	count(denials("GR-003", [endpoint({"private_service_connection": eh_connection, "tags": good_tags}, {})])) == 0
}

test_other_private_endpoints_are_ignored if {
	every after in [
		{"private_service_connection": [{"subresource_names": ["registry"]}]},
		{"private_service_connection": [{"subresource_names": null}]},
	] {
		count(denials("GR-003", [endpoint(after, {})])) == 0
	}
}

test_endpoint_with_unknown_target_needs_tags if {
	every unknown in [
		{"private_service_connection": true},
		{"private_service_connection": [{"subresource_names": true}]},
		{"private_service_connection": [{"subresource_names": [true]}]},
	] {
		count(denials("GR-003", [endpoint({}, unknown)])) == 4
	}
}
