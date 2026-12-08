package vnet.guardrails

import rego.v1

good_tags := {"cost_centre": "shared", "owner": "team", "environment": "test", "data_classification": "internal"}

plan(values) := {"planned_values": {"root_module": {"child_modules": [{"resources": [{
	"address": "module.network.azurerm_virtual_network.this",
	"mode": "managed",
	"type": "azurerm_virtual_network",
	"values": values,
}]}]}}}

test_compliant_nested_vnet if {
	result := deny with input as plan({"tags": good_tags})
	count(result) == 0
}

test_missing_empty_or_unknown_each_tag if {
	every key in required_tags {
		every tags in [
			object.remove(good_tags, {key}),
			object.union(good_tags, {key: ""}),
			object.union(good_tags, {key: null}),
		] {
			result := deny with input as plan({"tags": tags})
			count(result) == 1
			some msg in result
			contains(msg, sprintf("GR-003 module.network.azurerm_virtual_network.this: tag %s", [key]))
		}
	}
}

test_null_or_missing_tags if {
	every values in [{}, {"tags": null}, {"tags": "unknown"}] {
		result := deny with input as plan(values)
		count(result) == 4
	}
}

test_whitespace_only_value_denied if {
	every value in [" ", "\t\n"] {
		result := deny with input as plan({"tags": object.union(good_tags, {"owner": value})})
		count(result) == 1
	}
}

test_other_resources_and_data_sources_ignored if {
	other := {"planned_values": {"root_module": {"resources": [
		{"address": "other", "mode": "managed", "type": "azurerm_storage_account", "values": {}},
		{"address": "data.vnet", "mode": "data", "type": "azurerm_virtual_network", "values": {}},
	]}}}
	result := deny with input as other
	count(result) == 0
}

azapi_plan(kind, tags) := {"planned_values": {"root_module": {"child_modules": [{"resources": [{
	"address": "module.network.azapi_resource.vnet",
	"mode": "managed",
	"type": "azapi_resource",
	"values": {"type": kind, "tags": tags},
}]}]}}}

tag_denials(plan) := count({msg | some msg in deny with input as plan; startswith(msg, "GR-003 ")})

test_azapi_vnet_tags if {
	tag_denials(azapi_plan("Microsoft.Network/virtualNetworks@2024-07-01", good_tags)) == 0
	tag_denials(azapi_plan("Microsoft.Network/virtualNetworks@2024-07-01", {"owner": ""})) == 4
	tag_denials(azapi_plan("microsoft.network/virtualnetworks@2024-07-01", null)) == 4
}

test_azapi_child_and_other_types_ignored if {
	every kind in [
		"Microsoft.Network/virtualNetworks/subnets@2024-07-01",
		"Microsoft.Network/virtualNetworkGateways@2024-07-01",
		"Microsoft.Network/networkSecurityGroups@2024-07-01",
	] {
		tag_denials(azapi_plan(kind, null)) == 0
	}
}

azapi_change(type, after, unknown) := {"resource_changes": [{
	"address": "azapi_update_resource.x",
	"mode": "managed",
	"type": type,
	"change": {"after": after, "after_unknown": unknown},
}]}

test_unknown_resource_type_denied if {
	every type in ["azapi_resource", "azapi_update_resource"] {
		tag_denials(azapi_change(type, {}, {"type": true})) == 1
	}
}

test_update_cannot_remove_tags if {
	vnet_type := "Microsoft.Network/virtualNetworks@2024-07-01"
	update := "azapi_update_resource"
	tag_denials(azapi_change(update, {"type": vnet_type, "body": {"tags": null}}, {})) == 4
	tag_denials(azapi_change(update, {"type": vnet_type, "body": {"tags": {"owner": "team"}}}, {})) == 3
	tag_denials(azapi_change(update, {"type": vnet_type, "body": {}}, {"body": {"tags": true}})) == 4
	tag_denials(azapi_change(update, {"type": vnet_type}, {"body": true})) == 4
	tag_denials(azapi_change(update, {"type": vnet_type, "body": {"tags": good_tags}}, {})) == 0
	tag_denials(azapi_change(update, {"type": vnet_type, "body": {"properties": {}}}, {})) == 0
}
