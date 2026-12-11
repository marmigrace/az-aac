package blobstorage.guardrails

import rego.v1

# Requirement BLOB-STD-006: put a CanNotDelete lock on the storage account.
# This is a requirement-level control, not a guardrail.
#
# A new account has an unknown ID, so its lock's scope is unknown too. A lock
# then counts only when it is in the same module as the account. Terraform
# does not say in the plan which resource that lock points at, so a different
# CanNotDelete lock in the same module would also pass. Review the plan for that.

locks := managed("azurerm_management_lock")

module_of(resource) := object.get(resource, "module_address", "")

# Known level, and a scope that is the account itself or is not yet known.
locks_account(lock, account) if {
	set_to(lock, ["lock_level"], {"CanNotDelete"})
	object.get(lock.change.after_unknown, "scope", false) == true
	module_of(lock) == module_of(account)
}

locks_account(lock, account) if {
	set_to(lock, ["lock_level"], {"CanNotDelete"})
	object.get(lock.change.after_unknown, "scope", false) != true
	is_string(object.get(account.change.after, "id", null))
	lock.change.after.scope == account.change.after.id
}

locked(account) if {
	some lock in locks
	locks_account(lock, account)
}

deny contains msg if {
	some account in accounts
	not locked(account)
	msg := sprintf("BLOB-STD-006 %s: the storage account needs a CanNotDelete lock", [account.address])
}
