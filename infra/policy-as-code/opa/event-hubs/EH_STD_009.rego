package eventhubs.guardrails

import rego.v1

# Requirement EH-STD-009: put a CanNotDelete lock on the namespace.
# This is a requirement-level control, not a guardrail.
#
# A new namespace has an unknown ID, so its lock's scope is unknown too. A lock
# then counts only when it is in the same module as the namespace. Terraform
# does not say in the plan which resource that lock points at, so a different
# CanNotDelete lock in the same module would also pass. Review the plan for that.

locks := managed("azurerm_management_lock")

module_of(resource) := object.get(resource, "module_address", "")

# Known level, and a scope that is the namespace itself or is not yet known.
locks_namespace(lock, namespace) if {
	set_to(lock, ["lock_level"], {"CanNotDelete"})
	object.get(lock.change.after_unknown, "scope", false) == true
	module_of(lock) == module_of(namespace)
}

locks_namespace(lock, namespace) if {
	set_to(lock, ["lock_level"], {"CanNotDelete"})
	object.get(lock.change.after_unknown, "scope", false) != true
	is_string(object.get(namespace.change.after, "id", null))
	lock.change.after.scope == namespace.change.after.id
}

deny contains msg if {
	some namespace in namespaces
	not locked(namespace)
	msg := sprintf("EH-STD-009 %s: the namespace needs a CanNotDelete lock", [namespace.address])
}

locked(namespace) if {
	some lock in locks
	locks_namespace(lock, namespace)
}
