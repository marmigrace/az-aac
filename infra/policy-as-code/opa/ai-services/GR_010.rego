package aiservices.guardrails

import rego.v1

delete_only(change) if {
	change.actions == ["delete"]
	object.get(change, "after", null) == null
}

# GR-010 AIS-STD-005. Policy data must come from the authorised owner.
approved(change) if {
	regions := data.aac.allowedLocations
	is_array(regions)
	every code in regions {
		regex.match("^[a-z][a-z0-9]{2,29}$", code)
	}
	change.after.location in regions
	mask := object.get(change, "after_unknown", {})
	is_object(mask)
	object.get(mask, "location", false) == false
}

deny contains msg if {
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type == "azurerm_cognitive_account"
	not delete_only(resource.change)
	not approved(resource.change)
	msg := sprintf("GR-010 %s: require an approved account location", [object.get(resource, "address", "unknown")])
}
