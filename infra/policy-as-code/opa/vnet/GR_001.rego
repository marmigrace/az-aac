package vnet.guardrails

import rego.v1

# Azure reserved subnet names that cannot take an NSG. Exact match: any other
# spelling is not exempt. See VNet.md for the source of each name.
nsg_exempt := {"GatewaySubnet", "AzureFirewallSubnet", "AzureFirewallManagementSubnet", "RouteServerSubnet"}

# resource_changes, not planned_values, because after_unknown is needed to tell
# "NSG ID not known until apply" from "no NSG".
azapi_changes contains change if {
	some change in input.resource_changes
	change.mode == "managed"
	change.type in {"azapi_resource", "azapi_update_resource"}
	is_object(change.change.after)
}

of_type(change, arm_type) if startswith(lower(change.change.after.type), sprintf("%s@", [lower(arm_type)]))

unknown(change, path) if object.get(change.change.after_unknown, path, false) == true

# True when the value at path, or anything containing it, is unknown.
covered(change, path) if {
	some length in numbers.range(1, count(path))
	unknown(change, array.slice(path, 0, length))
}

# An update changes only what it sets, or what cannot be known.
touched(change, path) if object.get(change.change.after, path, "<absent>") != "<absent>"

touched(change, path) if covered(change, path)

# Standalone subnet resources.
subnets contains subnet if {
	some change in azapi_changes
	change.type == "azapi_resource"
	of_type(change, "Microsoft.Network/virtualNetworks/subnets")
	subnet := {
		"address": change.address,
		"name": object.get(change.change.after, "name", ""),
		"properties": object.get(change.change.after, ["body", "properties"], {}),
		"nsg_unknown": nsg_unknown(change, ["body", "properties"]),
	}
}

# Subnets declared inline in a virtual network body. An update entry can add a
# subnet, so it must be complete too.
subnets contains subnet if {
	some change in azapi_changes
	of_type(change, "Microsoft.Network/virtualNetworks")
	some i, inline in object.get(change.change.after, ["body", "properties", "subnets"], [])
	is_object(inline)
	subnet := {
		"address": sprintf("%s subnets[%d]", [change.address, i]),
		"name": object.get(inline, "name", ""),
		"properties": object.get(inline, "properties", {}),
		"nsg_unknown": nsg_unknown(change, ["body", "properties", "subnets", i, "properties"]),
	}
}

# Only an unknown ID counts. A wholly unknown object can resolve to null.
nsg_unknown(change, path) if {
	unknown(change, array.concat(path, ["networkSecurityGroup", "id"]))
} else := false

has_nsg(subnet) if subnet.nsg_unknown

has_nsg(subnet) if {
	id := subnet.properties.networkSecurityGroup.id
	is_string(id)
	id != ""
}

private(subnet) if subnet.properties.defaultOutboundAccess == false

deny contains msg if {
	some subnet in subnets
	not nsg_exempt[subnet.name]
	not has_nsg(subnet)
	msg := sprintf("GR-001 %s: subnet must have a network security group", [subnet.address])
}

deny contains msg if {
	some subnet in subnets
	not private(subnet)
	msg := sprintf("GR-001 %s: subnet must set defaultOutboundAccess to false", [subnet.address])
}

# Fail closed when the subnets themselves cannot be read from the plan.
deny contains msg if {
	some change in azapi_changes
	of_type(change, "Microsoft.Network/virtualNetworks")
	some path in [["body"], ["body", "properties"], ["body", "properties", "subnets"]]
	unknown(change, path)
	msg := sprintf("GR-001 %s: inline subnets are unknown and cannot be checked", [change.address])
}

# An unknown or null entry would otherwise be skipped.
deny contains msg if {
	some change in azapi_changes
	of_type(change, "Microsoft.Network/virtualNetworks")
	some i, inline in object.get(change.change.after, ["body", "properties", "subnets"], [])
	not is_object(inline)
	msg := sprintf("GR-001 %s subnets[%d]: subnet is unknown and cannot be checked", [change.address, i])
}

# A type that is not known could be a virtual network or subnet.
deny contains msg if {
	some change in azapi_changes
	unknown(change, ["type"])
	msg := sprintf("GR-001 %s: resource type is unknown and cannot be checked", [change.address])
}

# Updates to an existing subnet.
subnet_updates contains change if {
	some change in azapi_changes
	change.type == "azapi_update_resource"
	of_type(change, "Microsoft.Network/virtualNetworks/subnets")
}

deny contains msg if {
	some change in subnet_updates
	path := ["body", "properties", "defaultOutboundAccess"]
	touched(change, path)
	object.get(change.change.after, path, null) != false
	msg := sprintf("GR-001 %s: subnet must set defaultOutboundAccess to false", [change.address])
}

deny contains msg if {
	some change in subnet_updates
	touched(change, ["body", "properties", "networkSecurityGroup"])
	not nsg_exempt[object.get(change.change.after, "name", "")]
	not has_nsg({
		"properties": object.get(change.change.after, ["body", "properties"], {}),
		"nsg_unknown": nsg_unknown(change, ["body", "properties"]),
	})
	msg := sprintf("GR-001 %s: subnet must have a network security group", [change.address])
}
