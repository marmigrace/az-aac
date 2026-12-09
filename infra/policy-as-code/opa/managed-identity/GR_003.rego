package managedidentity.guardrails

import rego.v1

# Guardrail GR-003. Requirement: MI-STD-019.

required_tags := {"cost_centre", "owner", "environment", "data_classification"}

identities contains resource if {
	walk(input.planned_values.root_module, [_, resource])
	is_object(resource)
	object.get(resource, "mode", "") == "managed"
	resource.type == "azurerm_user_assigned_identity"
}

identity_tags(identity) := tags if {
	values := object.get(identity, "values", {})
	is_object(values)
	tags := object.get(values, "tags", {})
	is_object(tags)
} else := {}

nonblank(value) if {
	is_string(value)
	trim_space(value) != ""
}

deny contains msg if {
	some identity in identities
	some key in required_tags
	not nonblank(object.get(identity_tags(identity), key, null))
	msg := sprintf("GR-003 %s: tag %s must have a non-blank value", [identity.address, key])
}
