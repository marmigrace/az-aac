package vnet.guardrails

import rego.v1

required_tags := {"cost_centre", "owner", "environment", "data_classification"}

vnets contains resource if {
	walk(input.planned_values.root_module, [_, resource])
	is_object(resource)
	object.get(resource, "mode", "") == "managed"
	is_vnet(resource)
}

is_vnet(resource) if resource.type == "azurerm_virtual_network"

# The "@" excludes child types such as virtualNetworks/subnets.
is_vnet(resource) if {
	resource.type == "azapi_resource"
	startswith(lower(resource.values.type), "microsoft.network/virtualnetworks@")
}

vnet_tags(vnet) := tags if {
	values := object.get(vnet, "values", {})
	is_object(values)
	tags := object.get(values, "tags", {})
	is_object(tags)
} else := {}

deny contains msg if {
	some vnet in vnets
	some key in required_tags
	value := object.get(vnet_tags(vnet), key, null)
	not is_string(value)
	msg := sprintf("GR-003 %s: tag %s must have a non-empty value", [vnet.address, key])
}

deny contains msg if {
	some vnet in vnets
	some key in required_tags
	object.get(vnet_tags(vnet), key, null) == ""
	msg := sprintf("GR-003 %s: tag %s must have a non-empty value", [vnet.address, key])
}
