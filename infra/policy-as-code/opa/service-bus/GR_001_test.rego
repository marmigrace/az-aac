package servicebus.guardrails

import rego.v1

good_tags := {"cost_centre": "shared", "owner": "team", "environment": "test", "data_classification": "internal"}

good_rules := {"default_action": "Allow", "public_network_access_enabled": false}

good_namespace := {
	"public_network_access_enabled": false,
	"local_auth_enabled": false,
	"minimum_tls_version": "1.2",
	"network_rule_set": [good_rules],
	"tags": good_tags,
}

change(type, after) := changed(type, after, {})

changed(type, after, unknown) := {
	"address": sprintf("module.sb.%s.this", [type]),
	"mode": "managed",
	"type": type,
	"change": {"after": after, "after_unknown": unknown},
}

namespace(after) := change("azurerm_servicebus_namespace", after)

denials(guardrail, resources) := {msg |
	some msg in deny with input as {"resource_changes": resources}
	startswith(msg, guardrail)
}

test_compliant_namespace_passes if {
	target := namespace(object.union(good_namespace, {"id": "/one"}))
	protection := change("azurerm_management_lock", {"scope": "/one", "lock_level": "CanNotDelete"})
	result := deny with input as {"resource_changes": [target, protection]}
	count(result) == 0
}

with_rules(rules) := json.patch(good_namespace, [{"op": "replace", "path": "/network_rule_set", "value": rules}])

public_denial := "GR-001 module.sb.azurerm_servicebus_namespace.this: public network access must be explicitly disabled"

rules_denial := "GR-001 module.sb.azurerm_servicebus_namespace.this: network rules must explicitly disable public access"

deny_denial := "GR-001 module.sb.azurerm_servicebus_namespace.this: network rules must default to Deny when public access is not disabled"

test_default_action_is_free_while_public_access_is_off if {
	every rules in [
		good_rules,
		object.union(good_rules, {"default_action": "Deny"}),
		object.remove(good_rules, ["default_action"]),
	] {
		count(denials("GR-001", [namespace(with_rules([rules]))])) == 0
	}
	unknown := {"network_rule_set": [{"default_action": true}]}
	count(denials("GR-001", [changed("azurerm_servicebus_namespace", good_namespace, unknown)])) == 0
}

test_public_access_must_be_explicitly_disabled if {
	every after in [
		object.union(good_namespace, {"public_network_access_enabled": true}),
		object.union(good_namespace, {"public_network_access_enabled": "false"}),
		object.remove(good_namespace, ["public_network_access_enabled"]),
	] {
		denials("GR-001", [namespace(after)]) == {public_denial, deny_denial}
		denied := object.union(after, {"network_rule_set": [object.union(good_rules, {"default_action": "Deny"})]})
		denials("GR-001", [namespace(denied)]) == {public_denial}
	}
}

test_network_rules_must_disable_public_access if {
	every rules in [
		[object.union(good_rules, {"public_network_access_enabled": true})],
		[object.remove(good_rules, ["public_network_access_enabled"])],
		[good_rules, good_rules],
		[],
	] {
		denials("GR-001", [namespace(with_rules(rules))]) == {rules_denial, deny_denial}
	}
	denials("GR-001", [namespace(object.remove(good_namespace, ["network_rule_set"]))]) == {rules_denial, deny_denial}
	open := {"default_action": "Deny", "public_network_access_enabled": true}
	denials("GR-001", [namespace(with_rules([open]))]) == {rules_denial}
}

test_unknown_values_are_denied if {
	# The value is left in "after" so that only after_unknown can cause the denial.
	every unknown, expected in {
		{"public_network_access_enabled": true}: {public_denial, deny_denial},
		{"network_rule_set": true}: {rules_denial, deny_denial},
		{"network_rule_set": [{"public_network_access_enabled": true}]}: {rules_denial, deny_denial},
	} {
		denials("GR-001", [changed("azurerm_servicebus_namespace", good_namespace, unknown)]) == expected
	}
	open := with_rules([{"default_action": "Deny", "public_network_access_enabled": true}])
	unknown := {"network_rule_set": [{"default_action": true}]}
	denials("GR-001", [changed("azurerm_servicebus_namespace", open, unknown)]) == {rules_denial, deny_denial}
}

test_deleted_and_data_resources_are_ignored if {
	deleted := namespace(null)
	data_source := object.union(namespace({}), {"mode": "data"})
	count(denials("GR-001", [deleted, data_source])) == 0
}
