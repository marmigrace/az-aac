package vnet.guardrails

import rego.v1

subnet_type := "Microsoft.Network/virtualNetworks/subnets@2024-07-01"

nsg_id := "/subscriptions/example/resourceGroups/example/providers/Microsoft.Network/networkSecurityGroups/example"

good := {"networkSecurityGroup": {"id": nsg_id}, "defaultOutboundAccess": false}

change(kind, name, body, unknown) := {"resource_changes": [{
	"address": "module.network.azapi_resource.subnet[0]",
	"mode": "managed",
	"type": "azapi_resource",
	"change": {"after": {"type": kind, "name": name, "body": body}, "after_unknown": unknown},
}]}

subnet(name, properties) := change(subnet_type, name, {"properties": properties}, {})

denials(plan) := count({msg | some msg in deny with input as plan; startswith(msg, "GR-001 ")})

test_compliant_subnet if {
	denials(subnet("app", good)) == 0
}

test_missing_nsg_denied if {
	every nsg in [null, {}, {"id": ""}, {"id": null}] {
		denials(subnet("app", object.union(object.remove(good, {"networkSecurityGroup"}), {"networkSecurityGroup": nsg}))) == 1
	}
	denials(subnet("app", {"defaultOutboundAccess": false})) == 1
}

test_unknown_nsg_id_is_associated if {
	denials(change(
		subnet_type, "app",
		{"properties": {"networkSecurityGroup": {}, "defaultOutboundAccess": false}},
		{"body": {"properties": {"networkSecurityGroup": {"id": true}}}},
	)) == 0
}

# A wholly unknown object can resolve to null, so only an unknown ID counts.
test_wholly_unknown_nsg_object_denied if {
	denials(change(
		subnet_type, "app",
		{"properties": {"defaultOutboundAccess": false}},
		{"body": {"properties": {"networkSecurityGroup": true}}},
	)) == 1
}

test_default_outbound_must_be_false if {
	every value in [true, null, "false"] {
		denials(subnet("app", {"networkSecurityGroup": {"id": nsg_id}, "defaultOutboundAccess": value})) == 1
	}
	denials(subnet("app", {"networkSecurityGroup": {"id": nsg_id}})) == 1
}

test_reserved_subnets_need_no_nsg_but_must_be_private if {
	every name in ["GatewaySubnet", "AzureFirewallSubnet", "AzureFirewallManagementSubnet", "RouteServerSubnet"] {
		denials(subnet(name, {"defaultOutboundAccess": false})) == 0
		denials(subnet(name, {"defaultOutboundAccess": true})) == 1
	}
	denials(subnet("AzureBastionSubnet", {"defaultOutboundAccess": false})) == 1
	denials(subnet("gatewaysubnet", {"defaultOutboundAccess": false})) == 1
}

test_unknown_body_denied if {
	# Both subnet rules fire: neither property can be read.
	denials(change(subnet_type, "app", null, {"body": true})) == 2
}

test_inline_vnet_subnets if {
	vnet_type := "Microsoft.Network/virtualNetworks@2024-07-01"
	bad := {"name": "b", "properties": {"defaultOutboundAccess": false}}
	denials(change(vnet_type, "v", {"properties": {}}, {})) == 0
	denials(change(vnet_type, "v", {"properties": {"subnets": [{"name": "a", "properties": good}]}}, {})) == 0
	denials(change(vnet_type, "v", {"properties": {"subnets": [{"name": "a", "properties": good}, bad]}}, {})) == 1
	denials(change(vnet_type, "v", {"properties": {}}, {"body": {"properties": {"subnets": true}}})) == 1
}

test_other_types_data_sources_and_deletes_ignored if {
	denials(change("Microsoft.Network/routeTables@2024-07-01", "x", {}, {})) == 0
	denials({"resource_changes": [
		{"address": "data.x", "mode": "data", "type": "azapi_resource", "change": {"after": {"type": subnet_type}}},
		{"address": "gone", "mode": "managed", "type": "azapi_resource", "change": {"after": null}},
	]}) == 0
}

test_unknown_resource_type_denied if {
	plan := change(null, "app", {"properties": {"defaultOutboundAccess": false}}, {"type": true})
	denials(plan) == 1
}

test_unknown_inline_subnet_element_denied if {
	vnet_type := "Microsoft.Network/virtualNetworks@2024-07-01"
	denials(change(
		vnet_type, "v",
		{"properties": {"subnets": [{"name": "a", "properties": good}, null]}},
		{"body": {"properties": {"subnets": [{}, true]}}},
	)) == 1
}

update(kind, body, unknown) := {"resource_changes": [{
	"address": "azapi_update_resource.x",
	"mode": "managed",
	"type": "azapi_update_resource",
	"change": {"after": {"type": kind, "body": body}, "after_unknown": unknown},
}]}

test_update_cannot_weaken_a_subnet if {
	every properties in [
		{"defaultOutboundAccess": true},
		{"defaultOutboundAccess": null},
		{"networkSecurityGroup": null},
		{"networkSecurityGroup": {"id": ""}},
	] {
		denials(update(subnet_type, {"properties": properties}, {})) == 1
	}
	every unknown in [
		{"body": {"properties": {"defaultOutboundAccess": true}}},
		{"body": {"properties": {"networkSecurityGroup": true}}},
	] {
		denials(update(subnet_type, {"properties": {}}, unknown)) == 1
	}
	denials(update(subnet_type, null, {"body": true})) == 2
	denials(update(null, {}, {"type": true})) == 1
}

test_update_cannot_weaken_inline_subnets if {
	vnet_type := "Microsoft.Network/virtualNetworks@2024-07-01"
	bad := {"name": "b", "properties": {"defaultOutboundAccess": true, "networkSecurityGroup": {"id": nsg_id}}}
	denials(update(vnet_type, {"properties": {"subnets": [bad]}}, {})) == 1
	denials(update(vnet_type, {}, {"body": {"properties": {"subnets": true}}})) == 1
}

test_harmless_updates_pass if {
	vnet_type := "Microsoft.Network/virtualNetworks@2024-07-01"
	denials(update(subnet_type, {"properties": {"serviceEndpoints": []}}, {})) == 0
	denials(update(subnet_type, {"properties": good}, {})) == 0
	denials(update(subnet_type, {"properties": {"networkSecurityGroup": {}}}, {"body": {"properties": {"networkSecurityGroup": {"id": true}}}})) == 0
	denials(update(vnet_type, {"properties": {"enableVmProtection": true}}, {})) == 0
}
