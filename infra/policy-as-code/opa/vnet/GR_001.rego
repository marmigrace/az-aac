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
	change.type == "azapi_resource"
	is_object(change.change.after)
}

of_type(change, arm_type) if startswith(lower(change.change.after.type), sprintf("%s@", [lower(arm_type)]))

unknown(change, path) if object.get(change.change.after_unknown, path, false) == true

# Standalone subnet resources.
subnets contains subnet if {
	some change in azapi_changes
	of_type(change, "Microsoft.Network/virtualNetworks/subnets")
	subnet := {
		"address": change.address,
		"name": object.get(change.change.after, "name", ""),
		"properties": object.get(change.change.after, ["body", "properties"], {}),
		"nsg_unknown": nsg_unknown(change, ["body", "properties"]),
	}
}

# Subnets declared inline in a virtual network body.
subnets contains subnet if {
	some change in azapi_changes
	of_type(change, "Microsoft.Network/virtualNetworks")
	some i, inline in object.get(change.change.after, ["body", "properties", "subnets"], [])
	subnet := {
		"address": sprintf("%s subnets[%d]", [change.address, i]),
		"name": object.get(inline, "name", ""),
		"properties": object.get(inline, "properties", {}),
		"nsg_unknown": nsg_unknown(change, ["body", "properties", "subnets", i, "properties"]),
	}
}

nsg_unknown(change, path) if {
	unknown(change, array.concat(path, ["networkSecurityGroup"]))
} else if {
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
