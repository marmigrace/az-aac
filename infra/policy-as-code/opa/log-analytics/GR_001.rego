package loganalytics.guardrails

import rego.v1

# Guardrail GR-001. Requirements: LAW-STD-005, LAW-STD-006.
#
# The module's Azure Verified Module creates the workspace as azapi_resource, so
# the controls match that type and the ARM type inside it.

# resource_changes, not planned_values, because after_unknown is needed to fail
# closed on values that are not known until apply. Deletions have a null "after".
azapi_resources := {resource |
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type == "azapi_resource"
	is_object(resource.change.after)
}

of_type(prefix) := {resource |
	some resource in azapi_resources
	startswith(lower(resource.change.after.type), prefix)
}

workspaces := of_type("microsoft.operationalinsights/workspaces@")

# A value is unknown when it, or anything above it, is unknown.
unknown(resource, path) if {
	some length in numbers.range(1, count(path))
	object.get(resource.change.after_unknown, array.slice(path, 0, length), false) == true
}

# True only when the value at path is known at plan time and is allowed.
set_to(resource, path, allowed) if {
	not unknown(resource, path)
	object.get(resource.change.after, path, null) in allowed
}

deny contains msg if {
	some resource in workspaces
	not set_to(resource, ["body", "properties", "publicNetworkAccessForQuery"], {"Disabled"})
	msg := sprintf("GR-001 %s: public network access for query must be explicitly disabled", [resource.address])
}

deny contains msg if {
	some resource in workspaces
	not set_to(resource, ["body", "properties", "publicNetworkAccessForIngestion"], {"Disabled"})
	msg := sprintf("GR-001 %s: public network access for ingestion must be explicitly disabled", [resource.address])
}

# A resource whose type is not known could be a workspace.
deny contains msg if {
	some resource in azapi_resources
	unknown(resource, ["type"])
	msg := sprintf("GR-001 %s: the azapi resource type is not known, so it cannot be checked", [resource.address])
}
