package postgresql.guardrails

import rego.v1

# Allowed values per server parameter, compared without case.
allowed := {
	"require_secure_transport": {"on"},
	"ssl_min_protocol_version": {"tlsv1.2", "tlsv1.3"},
}

configurations := managed("azurerm_postgresql_flexible_server_configuration")

parameter(resource) := lower(resource.change.after.name) if is_string(resource.change.after.name)

secure(name, value) if {
	is_string(value)
	allowed[name][lower(value)]
}

deny contains msg if {
	some resource in configurations
	name := parameter(resource)
	allowed[name]
	not secure(name, object.get(resource.change.after, "value", null))
	msg := sprintf("GR-002 %s: %s must be one of %v", [resource.address, name, allowed[name]])
}

# Fail closed: a parameter whose name is unknown could be either TLS parameter.
deny contains msg if {
	some resource in configurations
	not parameter(resource)
	msg := sprintf("GR-002 %s: parameter name is unknown and cannot be checked", [resource.address])
}

module_of(resource) := object.get(resource, "module_address", "")

server_id(resource) := lower(resource.change.after.server_id) if is_string(resource.change.after.server_id)

# A known server_id must be this server's ID.
covers(server, config) if server_id(config) == lower(server.change.after.id)

# server_id is unknown until apply for a new server, so the parameter is matched
# by module. That is only unambiguous with one server in the module instance.
covers(server, config) if {
	not server_id(config)
	count({s.address | some s in servers; module_of(s) == module_of(server)}) == 1
}

deny contains msg if {
	some server in servers
	some name, _ in allowed
	declared := {c.address |
		some c in configurations
		module_of(c) == module_of(server)
		parameter(c) == name
		covers(server, c)
	}
	count(declared) == 0
	msg := sprintf("GR-002 %s: %s must be set explicitly for this server in the same module", [server.address, name])
}
