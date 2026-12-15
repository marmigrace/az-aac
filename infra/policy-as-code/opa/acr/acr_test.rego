package acr.guardrails

import rego.v1

good_values := {
	"public_network_access_enabled": false,
	"admin_enabled": false,
	"anonymous_pull_enabled": false,
	"tags": {"cost_centre": "shared", "owner": "team", "environment": "test", "data_classification": "internal"},
}

plan(values) := {"planned_values": {"root_module": {"child_modules": [{"resources": [{
	"address": "module.registry.azurerm_container_registry.this",
	"mode": "managed",
	"type": "azurerm_container_registry",
	"values": values,
}]}]}}}

# Selected fields do not establish private connectivity, identity,
# encryption or TLS configuration.
test_selected_fields_pass_for_nested_registry if {
	result := deny with input as plan(good_values)
	count(result) == 0
}

# An empty denial set alone does not establish that any registry was checked.
test_direct_invocation_without_managed_registry_has_no_denials if {
	every candidate in [
		{},
		{"planned_values": {"root_module": {}}},
		{"planned_values": {"root_module": {"resources": []}}},
		{"planned_values": {"root_module": {"resources": null}}},
		{"planned_values": {"root_module": {"resources": [{
			"mode": "data",
			"type": "azurerm_container_registry",
			"values": {},
		}]}}},
	] {
		result := deny with input as candidate
		count(result) == 0
	}
}

test_nonblank_tags_are_not_catalogue_validated if {
	tags := {key: "not-validated-against-catalogue" | some key in required_tags}
	result := deny with input as plan(object.union(good_values, {"tags": tags}))
	count({m | some m in result; startswith(m, "GR-003 ")}) == 0
}

test_public_true_or_unknown if {
	every values in [object.union(good_values, {"public_network_access_enabled": true}), object.remove(good_values, {"public_network_access_enabled"})] {
		result := deny with input as plan(values)
		count({m | some m in result; startswith(m, "GR-001 ")}) == 1
	}
}

test_admin_true_or_unknown if {
	every values in [object.union(good_values, {"admin_enabled": true}), object.remove(good_values, {"admin_enabled"})] {
		result := deny with input as plan(values)
		count({m | some m in result; startswith(m, "GR-002 ")}) == 1
	}
}

test_missing_empty_or_unknown_tag if {
	every tags in [
		object.remove(good_values.tags, {"owner"}),
		object.union(good_values.tags, {"owner": ""}),
		object.union(good_values.tags, {"owner": null}),
	] {
		result := deny with input as plan(object.union(object.remove(good_values, {"tags"}), {"tags": tags}))
		count({m | some m in result; startswith(m, "GR-003 ")}) == 1
	}
}

test_tag_whitespace_boundaries_for_each_required_key if {
	every key in required_tags {
		every value in [" ", "\t\n\r", "\t\n\u000b\u000c\r \u0085\u00a0\u1680\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u2028\u2029\u202f\u205f\u3000"] {
			tags := object.union(good_values.tags, {key: value})
			result := deny with input as plan(object.union(good_values, {"tags": tags}))
			count({m | some m in result; startswith(m, "GR-003 ")}) == 1
		}
		every value in [" \tteam\u00a0", "team name", "\u200b", "\u001c"] {
			tags := object.union(good_values.tags, {key: value})
			result := deny with input as plan(object.union(good_values, {"tags": tags}))
			count({m | some m in result; startswith(m, "GR-003 ")}) == 0
		}
	}
}

test_unrelated_resource_ignored if {
	other := {"planned_values": {"root_module": {"resources": [{"address": "other", "mode": "managed", "type": "azurerm_storage_account", "values": {}}]}}}
	result := deny with input as other
	count(result) == 0
}

test_registry_shaped_resource_input_is_ignored if {
	registry := {
		"address": "azurerm_container_registry.example",
		"mode": "managed",
		"type": "azurerm_container_registry",
		"values": good_values,
	}
	imitation := {"mode": "managed", "type": "azurerm_container_registry", "values": {}}
	other := {
		"address": "terraform_data.example",
		"mode": "managed",
		"type": "terraform_data",
		"values": {"input": {"registry": imitation, "child_modules": [{"resources": [imitation]}]}},
	}
	input_plan := {"planned_values": {"root_module": {"resources": [registry, other]}}}
	result := deny with input as input_plan
	count(result) == 0
}

test_noncompliant_deeply_nested_registry_is_denied if {
	bad := {
		"address": "module.outer.module.inner.azurerm_container_registry.bad",
		"mode": "managed",
		"type": "azurerm_container_registry",
		"values": {"public_network_access_enabled": true, "admin_enabled": true, "tags": {}},
	}
	input_plan := {"planned_values": {"root_module": {"child_modules": [{"child_modules": [{"resources": [bad]}]}]}}}
	result := deny with input as input_plan
	count({m | some m in result; startswith(m, "GR-001 module.outer.module.inner.")}) == 1
	count({m | some m in result; startswith(m, "GR-002 module.outer.module.inner.")}) == 1
	count({m | some m in result; startswith(m, "GR-003 module.outer.module.inner.")}) == 4
}

test_null_tags_fail_all if {
	result := deny with input as plan(object.union(good_values, {"tags": null}))
	count({m | some m in result; startswith(m, "GR-003 ")}) == 4
}

test_invalid_values_fail_all_controls if {
	every values in [null, [], "invalid"] {
		result := deny with input as plan(values)
		count({m | some m in result; startswith(m, "GR-001 ")}) == 1
		count({m | some m in result; startswith(m, "GR-002 ")}) == 1
		count({m | some m in result; startswith(m, "GR-003 ")}) == 4
	}
}

test_missing_address_does_not_hide_violations if {
	bad := {"planned_values": {"root_module": {"resources": [{
		"mode": "managed",
		"type": "azurerm_container_registry",
		"values": {},
	}]}}}
	result := deny with input as bad
	count({m | some m in result; startswith(m, "GR-001 <unknown address>")}) == 1
	count({m | some m in result; startswith(m, "GR-002 <unknown address>")}) == 1
	count({m | some m in result; startswith(m, "GR-003 <unknown address>")}) == 4
}

test_safe_decision_has_evidence_for_every_rule if {
	result := decision with input as plan(good_values)
	result.deny == []
	count(result.evaluations) == 5
	every id in ["GR-001", "GR-002", "GR-003", "ACR-STD-004", "ACR-STD-005"] {
		{"address": "module.registry.azurerm_container_registry.this", "id": id, "passed": true} in result.evaluations
	}
}

test_decision_reports_actual_failures_once_per_rule if {
	values := object.union(object.remove(good_values, {"tags"}), {"admin_enabled": true})
	candidate := plan(values)
	result := decision with input as candidate
	messages := deny with input as candidate
	result.deny == sort(messages)
	count(result.deny) == 6
	count(result.evaluations) == 5
	{e.id | some e in result.evaluations; e.passed == false} == {"GR-002", "GR-003", "ACR-STD-004"}
	{e.id | some e in result.evaluations; e.passed == true} == {"GR-001", "ACR-STD-005"}
}

test_empty_input_has_no_evaluations if {
	result := decision with input as {}
	result == {"deny": [], "evaluations": []}
}
