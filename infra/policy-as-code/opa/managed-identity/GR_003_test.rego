package managedidentity.guardrails

import rego.v1

good_tags := {"cost_centre": "shared", "owner": "team", "environment": "test", "data_classification": "internal"}

plan(values) := {"planned_values": {"root_module": {"child_modules": [{"resources": [{
	"address": "module.identity.azurerm_user_assigned_identity.this",
	"mode": "managed",
	"type": "azurerm_user_assigned_identity",
	"values": values,
}]}]}}}

# GR-003: the identity carries the four tags, non-blank.
test_compliant_identity_is_not_denied if {
	result := deny with input as plan({"tags": good_tags})
	count(result) == 0
}

test_missing_empty_or_null_tag_is_denied_by_name if {
	every key in required_tags {
		every tags in [
			object.remove(good_tags, {key}),
			object.union(good_tags, {key: ""}),
			object.union(good_tags, {key: null}),
		] {
			result := deny with input as plan({"tags": tags})
			count(result) == 1
			some msg in result
			contains(msg, sprintf("GR-003 module.identity.azurerm_user_assigned_identity.this: tag %s", [key]))
		}
	}
}

test_whitespace_only_value_denied if {
	every value in [" ", "\t\n"] {
		result := deny with input as plan({"tags": object.union(good_tags, {"owner": value})})
		count(result) == 1
	}
}

test_null_missing_or_unknown_tags_deny_all_four if {
	every values in [{}, {"tags": null}, {"tags": "unknown"}] {
		result := deny with input as plan(values)
		count(result) == 4
	}
}

test_other_resources_and_data_sources_ignored if {
	other := {"planned_values": {"root_module": {"resources": [
		{"address": "other", "mode": "managed", "type": "azurerm_management_lock", "values": {}},
		{"address": "data.identity", "mode": "data", "type": "azurerm_user_assigned_identity", "values": {}},
	]}}}
	result := deny with input as other
	count(result) == 0
}
