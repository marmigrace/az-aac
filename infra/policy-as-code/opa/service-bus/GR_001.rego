package servicebus.guardrails

import rego.v1

# Guardrail GR-001. Requirements: SB-STD-002.

# resource_changes, not planned_values, because after_unknown is needed to fail
# closed on values that are not known until apply. Deletions have a null "after".
managed(type) := {resource |
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type == type
	is_object(resource.change.after)
}

namespaces := managed("azurerm_servicebus_namespace")

# True only when the value at path is known at plan time and is allowed.
set_to(resource, path, allowed) if {
	object.get(resource.change.after_unknown, path, false) != true
	object.get(resource.change.after, path, null) in allowed
}

deny contains msg if {
	some namespace in namespaces
	not set_to(namespace, ["public_network_access_enabled"], {false})
	msg := sprintf("GR-001 %s: public network access must be explicitly disabled", [namespace.address])
}

rules_closed(namespace) if {
	object.get(namespace.change.after_unknown, "network_rule_set", false) != true
	count(namespace.change.after.network_rule_set) == 1
	set_to(namespace, ["network_rule_set", 0, "public_network_access_enabled"], {false})
}

deny contains msg if {
	some namespace in namespaces
	not rules_closed(namespace)
	msg := sprintf("GR-001 %s: network rules must explicitly disable public access", [namespace.address])
}

public_access_off(namespace) if {
	set_to(namespace, ["public_network_access_enabled"], {false})
	rules_closed(namespace)
}

# default_action has no effect while public access is off. It is required once a
# public path is open, so an approved exception for that path does not cover it.
deny contains msg if {
	some namespace in namespaces
	not public_access_off(namespace)
	not set_to(namespace, ["network_rule_set", 0, "default_action"], {"Deny"})
	msg := sprintf("GR-001 %s: network rules must default to Deny when public access is not disabled", [namespace.address])
}
