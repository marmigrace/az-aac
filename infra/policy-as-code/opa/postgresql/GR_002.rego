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

# server_id is unknown until apply, so a parameter is matched to a server by
# module: each module instance needs one of each parameter per server in it.
deny contains msg if {
	some server in servers
	some name, _ in allowed
	path := module_of(server)
	declared := count({c.address | some c in configurations; module_of(c) == path; parameter(c) == name})
	declared < count({s.address | some s in servers; module_of(s) == path})
	msg := sprintf("GR-002 %s: %s must be set explicitly in the same module", [server.address, name])
}
