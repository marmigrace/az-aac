package aisearch.guardrails

import rego.v1

# GR-001 SEA-STD-001. No endpoint, DNS or bypass assertion.

private_access(change) if {
	object.get(object.get(change, "after_unknown", {}), "public_network_access_enabled", false) == false
	change.after.public_network_access_enabled == false
}

deny contains msg if {
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type == "azurerm_search_service"
	is_object(resource.change.after)

	not private_access(resource.change)
	msg := sprintf("GR-001 %s: disable public network access", [resource.address])
}
