package eventhubs.guardrails

import rego.v1

delete_only(change) if {
	change.actions == ["delete"]
	object.get(change, "after", null) == null
}

# GR-004 EH-STD-004.
local_auth_disabled(change) if {
	mask := object.get(change, "after_unknown", {})
	is_object(mask)
	object.get(mask, "local_authentication_enabled", false) == false
	change.after.local_authentication_enabled == false
}

deny contains msg if {
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type == "azurerm_eventhub_namespace"
	not delete_only(resource.change)
	not local_auth_disabled(resource.change)
	msg := sprintf("GR-004 %s: explicitly disable %s", [object.get(resource, "address", "unknown"), "local_authentication_enabled"])
}
