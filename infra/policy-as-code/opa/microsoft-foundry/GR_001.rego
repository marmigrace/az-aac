package foundry.guardrails

import rego.v1

# GR-001 FND-STD-001. No endpoint, DNS or bypass assertion.

known_kind(change) if {
	object.get(object.get(change, "after_unknown", {}), "kind", false) == false
	regex.match("^[A-Za-z][A-Za-z0-9.]*$", change.after.kind)
}

other_account(change) if {
	known_kind(change)
	lower(change.after.kind) != "aiservices"
}

private_access(change) if {
	known_kind(change)
	object.get(object.get(change, "after_unknown", {}), "public_network_access_enabled", false) == false
	change.after.public_network_access_enabled == false
}

deny contains msg if {
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type == "azurerm_cognitive_account"
	is_object(resource.change.after)
	not other_account(resource.change)
	not private_access(resource.change)
	msg := sprintf("GR-001 %s: confirm account kind and disable public network access", [resource.address])
}
