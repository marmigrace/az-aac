package acr.guardrails

import rego.v1

required_tags := {"cost_centre", "owner", "environment", "data_classification"}

registry_tags(registry) := tags if {
	tags := object.get(registry_values(registry), "tags", {})
	is_object(tags)
} else := {}

valid_tag(tags, key) if {
	value := tags[key]
	is_string(value)
	trim_space(value) != ""
}

results contains result if {
	some registry in registries
	tags := registry_tags(registry)
	failures := {sprintf("tag %s must have a non-blank value", [key]) |
		some key in required_tags
		not valid_tag(tags, key)
	}
	result := {"address": registry_address(registry), "id": "GR-003", "failures": failures}
}
