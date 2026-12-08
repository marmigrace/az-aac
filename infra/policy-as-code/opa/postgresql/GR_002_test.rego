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
