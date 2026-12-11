package servicebus.guardrails

import rego.v1

# Guardrail GR-003. Requirements: SB-STD-011.

required_tags := {"cost_centre", "owner", "environment", "data_classification"}

taggable contains namespace if some namespace in namespaces

# Service Bus private endpoints, and any whose target cannot be known.
taggable contains endpoint if {
	some endpoint in managed("azurerm_private_endpoint")
	targets_service_bus(endpoint)
}

targets_service_bus(endpoint) if {
	some connection in endpoint.change.after.private_service_connection
	some name in connection.subresource_names
	lower(name) == "namespace"
}

targets_service_bus(endpoint) if endpoint.change.after_unknown.private_service_connection == true

targets_service_bus(endpoint) if {
	some connection in endpoint.change.after_unknown.private_service_connection
	connection.subresource_names == true
}

targets_service_bus(endpoint) if {
	some connection in endpoint.change.after_unknown.private_service_connection
	some flag in connection.subresource_names
	flag == true
}

nonblank(resource, key) if {
	object.get(resource.change.after_unknown, ["tags", key], false) != true
	object.get(resource.change.after_unknown, "tags", false) != true
	value := object.get(resource.change.after, ["tags", key], null)
	is_string(value)
	trim_space(value) != ""
}

deny contains msg if {
	some resource in taggable
	some key in required_tags
	not nonblank(resource, key)
	msg := sprintf("GR-003 %s: tag %s must have a non-blank value", [resource.address, key])
}
