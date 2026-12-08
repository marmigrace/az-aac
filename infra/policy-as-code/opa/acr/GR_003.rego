package acr.guardrails

import rego.v1

required_tags := {"cost_centre", "owner", "environment", "data_classification"}

registry_tags(registry) := tags if {
	tags := object.get(registry_values(registry), "tags", {})
	is_object(tags)
} else := {}

deny contains msg if {
	some registry in registries
	tags := registry_tags(registry)
	some key in required_tags
	value := object.get(tags, key, null)
	not is_string(value)
	msg := sprintf("GR-003 %s: tag %s must have a non-blank value", [registry_address(registry), key])
}

deny contains msg if {
	some registry in registries
	tags := registry_tags(registry)
	some key in required_tags
	value := object.get(tags, key, null)
	is_string(value)
	trim_space(value) == ""
	msg := sprintf("GR-003 %s: tag %s must have a non-blank value", [registry_address(registry), key])
}
