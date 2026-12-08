package postgresql.guardrails

import rego.v1

endpoint(after, unknown) := changed("azurerm_private_endpoint", after, unknown)

pg_connection := [{"subresource_names": ["postgresqlServer"]}]

test_server_tags_missing_blank_or_unknown if {
	every tags in [
		object.remove(good_tags, {"owner"}),
		object.union(good_tags, {"owner": ""}),
		object.union(good_tags, {"owner": " \t"}),
		object.union(good_tags, {"owner": null}),
	] {
		replaced := json.patch(server, [{"op": "replace", "path": "/change/after/tags", "value": tags}])
		count(denials("GR-003", [replaced])) == 1
	}
	count(denials("GR-003", [json.remove(server, ["change/after/tags"])])) == 4
}

test_postgresql_private_endpoint_needs_tags if {
	count(denials("GR-003", [endpoint({"private_service_connection": pg_connection}, {})])) == 4
	count(denials("GR-003", [endpoint({"private_service_connection": pg_connection, "tags": good_tags}, {})])) == 0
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
