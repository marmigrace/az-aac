package loganalytics.guardrails

import rego.v1

# Guardrail GR-003. Requirement: LAW-STD-027.

required_tags := {"cost_centre", "owner", "environment", "data_classification"}

nonblank(resource, key) if {
	not unknown(resource, ["tags", key])
	value := object.get(resource.change.after, ["tags", key], null)
	is_string(value)
	trim_space(value) != ""
}

deny contains msg if {
	some resource in workspaces
	some key in required_tags
	not nonblank(resource, key)
	msg := sprintf("GR-003 %s: tag %s must have a non-blank value", [resource.address, key])
}
