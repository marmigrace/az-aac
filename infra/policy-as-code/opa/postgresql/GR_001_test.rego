package postgresql.guardrails

import rego.v1

good_tags := {"cost_centre": "shared", "owner": "team", "environment": "test", "data_classification": "internal"}

change(type, after) := changed(type, after, {})

changed(type, after, unknown) := {
	"address": sprintf("module.pg.%s.this", [type]),
	"module_address": "module.pg",
	"mode": "managed",
	"type": type,
	"change": {"after": after, "after_unknown": unknown},
}

server := change("azurerm_postgresql_flexible_server", {"public_network_access_enabled": false, "tags": good_tags})

config(name, value) := change("azurerm_postgresql_flexible_server_configuration", {"name": name, "value": value})

good_configs := [config("require_secure_transport", "on"), config("ssl_min_protocol_version", "TLSv1.2")]

plan(resources) := {"resource_changes": resources}

denials(guardrail, resources) := {msg |
	some msg in deny with input as plan(resources)
	startswith(msg, guardrail)
}

test_compliant_plan_passes if {
	result := deny with input as plan(array.concat([server], good_configs))
	count(result) == 0
}

test_public_access_must_be_explicitly_disabled if {
	every after in [{"public_network_access_enabled": true}, {}, {"public_network_access_enabled": "false"}] {
		count(denials("GR-001", [change("azurerm_postgresql_flexible_server", after)])) == 1
	}
}

test_any_firewall_rule_is_denied if {
	rule := change("azurerm_postgresql_flexible_server_firewall_rule", {"name": "office"})
	count(denials("GR-001", [server, rule])) == 1
}

test_deleted_and_data_resources_are_ignored if {
	deleted := change("azurerm_postgresql_flexible_server_firewall_rule", null)
	data_source := object.union(change("azurerm_postgresql_flexible_server", {}), {"mode": "data"})
	count(denials("GR-001", [deleted, data_source])) == 0
}
