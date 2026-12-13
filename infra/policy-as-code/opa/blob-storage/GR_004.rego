package blobstorage.guardrails

import rego.v1

delete_only(change) if {
	change.actions == ["delete"]
	object.get(change, "after", null) == null
}

# GR-004 BLOB-STD-002.
auth_disabled(change, field) if {
	mask := object.get(change, "after_unknown", {})
	is_object(mask)
	object.get(mask, field, false) == false
	change.after[field] == false
}

deny contains msg if {
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type == "azurerm_storage_account"
	not delete_only(resource.change)
	some field in ["shared_access_key_enabled", "allow_nested_items_to_be_public"]
	not auth_disabled(resource.change, field)
	msg := sprintf("GR-004 %s: explicitly disable %s", [object.get(resource, "address", "unknown"), field])
}
