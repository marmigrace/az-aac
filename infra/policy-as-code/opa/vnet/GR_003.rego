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

nonblank(value) if {
	is_string(value)
	trim_space(value) != ""
}

deny contains msg if {
	some vnet in vnets
	some key in required_tags
	not nonblank(object.get(vnet_tags(vnet), key, null))
	msg := sprintf("GR-003 %s: tag %s must have a non-blank value", [vnet.address, key])
}

# An azapi update resource carries VNet tags inside its body.
deny contains msg if {
	some change in azapi_changes
	change.type == "azapi_update_resource"
	of_type(change, "Microsoft.Network/virtualNetworks")
	touched(change, ["body", "tags"])
	some key in required_tags
	not nonblank(object.get(change.change.after, ["body", "tags", key], null))
	msg := sprintf("GR-003 %s: tag %s must have a non-blank value", [change.address, key])
}

# A type that is not known could be a virtual network.
deny contains msg if {
	some change in azapi_changes
	unknown(change, ["type"])
	msg := sprintf("GR-003 %s: resource type is unknown and cannot be checked", [change.address])
}
