package blobstorage.guardrails

import rego.v1

# Guardrail GR-001. Requirements: BLOB-STD-001.

# resource_changes, not planned_values, because after_unknown is needed to fail
# closed on values that are not known until apply. Deletions have a null "after".
managed(type) := {resource |
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type == type
	is_object(resource.change.after)
}

accounts := managed("azurerm_storage_account")

# True only when the value at path is known at plan time and is allowed.
set_to(resource, path, allowed) if {
	object.get(resource.change.after_unknown, path, false) != true
	object.get(resource.change.after, path, null) in allowed
}

deny contains msg if {
	some account in accounts
	not set_to(account, ["public_network_access_enabled"], {false})
	msg := sprintf("GR-001 %s: public network access must be explicitly disabled", [account.address])
}
