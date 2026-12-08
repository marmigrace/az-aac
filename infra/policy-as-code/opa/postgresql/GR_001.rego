package postgresql.guardrails

import rego.v1

# resource_changes, not planned_values, because after_unknown is needed to fail
# closed on values that are not known until apply. Deletions have a null "after".
managed(type) := {resource |
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type == type
	is_object(resource.change.after)
}

servers := managed("azurerm_postgresql_flexible_server")

deny contains msg if {
	some server in servers
	object.get(server.change.after, "public_network_access_enabled", null) != false
	msg := sprintf("GR-001 %s: public network access must be explicitly disabled", [server.address])
}

deny contains msg if {
	some rule in managed("azurerm_postgresql_flexible_server_firewall_rule")
	msg := sprintf("GR-001 %s: firewall rules are not allowed; use private connectivity", [rule.address])
}
