package eventhubs.guardrails

import rego.v1

good_tags := {"cost_centre": "shared", "owner": "team", "environment": "test", "data_classification": "internal"}

good_rules := {"default_action": "Deny", "public_network_access_enabled": false}

good_namespace := {
	"public_network_access_enabled": false,
	"local_authentication_enabled": false,
	"minimum_tls_version": "1.2",
	"network_rulesets": [good_rules],
	"tags": good_tags,
}

change(type, after) := changed(type, after, {})

changed(type, after, unknown) := {
	"address": sprintf("module.eh.%s.this", [type]),
	"mode": "managed",
	"type": type,
	"change": {"after": after, "after_unknown": unknown},
}

namespace(after) := change("azurerm_eventhub_namespace", after)

denials(guardrail, resources) := {msg |
	some msg in deny with input as {"resource_changes": resources}
	startswith(msg, guardrail)
}

test_compliant_namespace_passes if {
	locked := [ns(good_namespace), lock({"lock_level": "CanNotDelete"}, {"scope": true})]
	result := deny with input as {"resource_changes": locked}
	count(result) == 0
}

test_public_access_must_be_explicitly_disabled if {
	every after in [
		object.union(good_namespace, {"public_network_access_enabled": true}),
		object.union(good_namespace, {"public_network_access_enabled": "false"}),
		object.remove(good_namespace, ["public_network_access_enabled"]),
	] {
		count(denials("GR-001", [namespace(after)])) == 1
	}
}

test_network_rules_must_deny_with_public_access_disabled if {
	every rules in [
		[object.union(good_rules, {"default_action": "Allow"})],
		[object.union(good_rules, {"public_network_access_enabled": true})],
		[object.remove(good_rules, ["default_action"])],
		[good_rules, good_rules],
		[],
	] {
		after := json.patch(good_namespace, [{"op": "replace", "path": "/network_rulesets", "value": rules}])
		count(denials("GR-001", [namespace(after)])) == 1
	}
	count(denials("GR-001", [namespace(object.remove(good_namespace, ["network_rulesets"]))])) == 1
}

test_unknown_values_are_denied if {
	every unknown in [
		{"public_network_access_enabled": true},
		{"network_rulesets": true},
		{"network_rulesets": [{"default_action": true}]},
		{"network_rulesets": [{"public_network_access_enabled": true}]},
	] {
		# The value is left in "after" so that only after_unknown can cause the denial.
		count(denials("GR-001", [changed("azurerm_eventhub_namespace", good_namespace, unknown)])) == 1
	}
}

test_deleted_and_data_resources_are_ignored if {
	deleted := namespace(null)
	data_source := object.union(namespace({}), {"mode": "data"})
	count(denials("GR-001", [deleted, data_source])) == 0
}
