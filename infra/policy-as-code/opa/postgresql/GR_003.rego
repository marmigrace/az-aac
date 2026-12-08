package postgresql.guardrails

import rego.v1

required_tags := {"cost_centre", "owner", "environment", "data_classification"}

taggable contains server if some server in servers

# Private endpoints for PostgreSQL, and any whose target cannot be known.
taggable contains endpoint if {
	some endpoint in managed("azurerm_private_endpoint")
	targets_postgresql(endpoint)
}

targets_postgresql(endpoint) if {
	some connection in endpoint.change.after.private_service_connection
	some name in connection.subresource_names
	lower(name) == "postgresqlserver"
}

targets_postgresql(endpoint) if endpoint.change.after_unknown.private_service_connection == true

targets_postgresql(endpoint) if {
	some connection in endpoint.change.after_unknown.private_service_connection
	connection.subresource_names == true
}

targets_postgresql(endpoint) if {
	some connection in endpoint.change.after_unknown.private_service_connection
	some flag in connection.subresource_names
	flag == true
}

nonblank(value) if {
	is_string(value)
	trim_space(value) != ""
}

deny contains msg if {
	some resource in taggable
	some key in required_tags
	not nonblank(object.get(resource.change.after, ["tags", key], null))
	msg := sprintf("GR-003 %s: tag %s must have a non-blank value", [resource.address, key])
}
