package eventhubs.guardrails

import rego.v1

# Guardrail GR-001. Requirements: EH-STD-001.

# resource_changes, not planned_values, because after_unknown is needed to fail
# closed on values that are not known until apply. Deletions have a null "after".
managed(type) := {resource |
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type == type
	is_object(resource.change.after)
}

namespaces := managed("azurerm_eventhub_namespace")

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

closed_rules(namespace) if {
	object.get(namespace.change.after_unknown, "network_rulesets", false) != true
	count(namespace.change.after.network_rulesets) == 1
	set_to(namespace, ["network_rulesets", 0, "default_action"], {"Deny"})
	set_to(namespace, ["network_rulesets", 0, "public_network_access_enabled"], {false})
}

deny contains msg if {
	some namespace in namespaces
	not closed_rules(namespace)
	msg := sprintf("GR-001 %s: network rules must default to Deny with public access disabled", [namespace.address])
}
