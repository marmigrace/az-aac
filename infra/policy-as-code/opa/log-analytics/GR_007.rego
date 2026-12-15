package loganalytics.guardrails

import rego.v1

delete_only(change) if {
	change.actions == ["delete"]
	object.get(change, "after", null) == null
}

# GR-007 LAW-STD-017. Pilot range only. Inspect the real table overrides separately.
retention_valid(change) if {
	is_object(change.after_unknown)
	not change.after_unknown.type == true
	startswith(lower(change.after.type), "microsoft.operationalinsights/workspaces@")
	regex.match("^[^@]+@[^@]+$", change.after.type)
	not contains(change.after.type, "${")
	not change.after_unknown.body == true
	not change.after_unknown.body.properties == true
	not change.after_unknown.body.properties.retentionInDays == true
	days := change.after.body.properties.retentionInDays
	is_number(days)
	days == floor(days)
	days >= 30
	days <= 730
}

other_resource(change) if {
	is_object(change.after_unknown)
	not change.after_unknown.type == true
	kind := lower(change.after.type)
	regex.match("^[^@]+/[^@]+@[^@]+$", kind)
	not contains(kind, "${")
	not startswith(kind, "microsoft.operationalinsights/workspaces@")
}

deny contains msg if {
	some r in input.resource_changes
	r.mode == "managed"
	r.type == "azapi_resource"
	not delete_only(r.change)
	not other_resource(r.change)
	not retention_valid(r.change)
	msg := sprintf("GR-007 %s: verify workspace type and default retention from 30 to 730 days", [object.get(r, "address", "unknown")])
}
