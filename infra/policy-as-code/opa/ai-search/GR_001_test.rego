package aisearch.guardrails

import rego.v1

flag := "public_network_access_enabled"
good := {"local_authentication_enabled": false, "public_network_access_enabled": false}
scope := {"local_authentication_enabled": false}

resource(after, unknown) := {
	"type": "azurerm_search_service",
	"address": "module.this.azurerm_search_service.this",
	"mode": "managed",
	"change": {"after": after, "after_unknown": unknown},
}

denials(resources) := result if {
	result := deny with input as {"resource_changes": resources}
}

test_sea_std_001_disabled if {
	count(denials([resource(good, {})])) == 0
}

test_explicit_boolean_required if {
	every value in [true, null, 0, "false"] {
		count(denials([resource(object.union(scope, {flag: value}), {})])) == 1
	}
	count(denials([resource(scope, {})])) == 1
}

test_unknown_wins_over_placeholder if {
	count(denials([resource(good, {flag: true})])) == 1
}

test_scope_excludes_data_deletion_and_unrelated_types if {
	data_source := object.union(resource(scope, {}), {"mode": "data"})
	unrelated := object.union(resource(scope, {}), {"type": "azurerm_resource_group"})
	deleted := object.union(resource(null, {}), {"change": {"actions": ["delete"], "after": null}})
	count(denials([data_source, unrelated, deleted])) == 0
}
