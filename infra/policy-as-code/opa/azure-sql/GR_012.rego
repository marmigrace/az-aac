package azuresql.guardrails

import rego.v1

delete_only(change) if {
	change.actions == ["delete"]
	object.get(change, "after", null) == null
}

# GR-012 SQL-STD-007. A planned repair does not remove a drift finding.
sql_server(resource) if {
	resource.mode == "managed"
	resource.type == "azurerm_mssql_server"
}

enabled(change) if {
	change.after.express_vulnerability_assessment_enabled == true
	mask := object.get(change, "after_unknown", {})
	is_object(mask)
	object.get(mask, "express_vulnerability_assessment_enabled", false) == false
}

deny contains msg if {
	some resource in input.resource_changes
	sql_server(resource)
	not delete_only(resource.change)
	not enabled(resource.change)
	msg := sprintf("GR-012 %s: require express vulnerability assessment", [object.get(resource, "address", "unknown")])
}

deny contains msg if {
	some resource in input.resource_drift
	sql_server(resource)
	not enabled(resource.change)
	msg := sprintf("GR-012 %s: investigate observed assessment loss before closing drift", [object.get(resource, "address", "unknown")])
}
