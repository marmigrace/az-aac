package postgresql.guardrails

import rego.v1

test_both_tls_parameters_are_required if {
	count(denials("GR-002", [server])) == 2
	count(denials("GR-002", [server, config("require_secure_transport", "on")])) == 1
}

test_weak_or_unknown_values_are_denied if {
	every resources in [
		[config("require_secure_transport", "off"), config("ssl_min_protocol_version", "TLSv1.3")],
		[config("require_secure_transport", "ON"), config("ssl_min_protocol_version", "TLSv1.1")],
		[config("require_secure_transport", "on"), changed(
			"azurerm_postgresql_flexible_server_configuration",
			{"name": "ssl_min_protocol_version"}, {"value": true},
		)],
	] {
		count(denials("GR-002", array.concat([server], resources))) == 1
	}
}

test_unknown_parameter_name_is_denied if {
	hidden := changed("azurerm_postgresql_flexible_server_configuration", {"value": "off"}, {"name": true})
	count(denials("GR-002", array.concat([server, hidden], good_configs))) == 1
}

test_other_parameters_are_ignored if {
	count(denials("GR-002", array.concat([server, config("log_connections", "off")], good_configs))) == 0
}

test_parameters_in_another_module_do_not_count if {
	elsewhere := [object.union(c, {"module_address": "module.other"}) | some c in good_configs]
	count(denials("GR-002", array.concat([server], elsewhere))) == 2
}

test_one_parameter_set_does_not_cover_two_servers if {
	second := object.union(server, {"address": "module.pg.azurerm_postgresql_flexible_server.second"})
	count(denials("GR-002", array.concat([server, second], good_configs))) == 4
}

server_a := "/subscriptions/example/resourceGroups/example/providers/Microsoft.DBforPostgreSQL/flexibleServers/a"

with_id(resource, key, id) := json.patch(resource, [{"op": "add", "path": sprintf("/change/after/%s", [key]), "value": id}])

second_server := object.union(server, {"address": "module.pg.azurerm_postgresql_flexible_server.second"})

copies(id) := [object.union(with_id(c, "server_id", id), {"address": sprintf("%s_copy", [c.address])}) | some c in good_configs]

test_parameters_pointing_at_one_server_do_not_cover_another if {
	first := with_id(server, "id", server_a)
	second := with_id(second_server, "id", sprintf("%s-b", [server_a]))
	configs := array.concat([with_id(c, "server_id", server_a) | some c in good_configs], copies(server_a))
	count(denials("GR-002", array.concat([first, second], configs))) == 2
}

test_parameters_for_an_external_server_do_not_count if {
	external := [with_id(c, "server_id", server_a) | some c in good_configs]
	count(denials("GR-002", array.concat([server], external))) == 2
}

test_parameters_for_the_known_server_count if {
	first := with_id(server, "id", server_a)
	configs := [with_id(c, "server_id", upper(server_a)) | some c in good_configs]
	count(denials("GR-002", array.concat([first], configs))) == 0
}

# Unknown server IDs cannot be matched when a module instance has two servers.
test_two_new_servers_in_one_module_instance_cannot_be_matched if {
	configs := array.concat(good_configs, copies(null))
	count(denials("GR-002", array.concat([server, second_server], configs))) == 4
}
