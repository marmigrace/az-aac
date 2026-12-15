package servicebus.guardrails

import rego.v1

# Requirement SB-STD-010: put a CanNotDelete lock on the namespace.
# This is a requirement-level control, not a guardrail.
#
# Apply the production baseline to every target. Tags cannot prove an exemption.
# Only a resolved resource ID binds a lock to its namespace.
locks := managed("azurerm_management_lock")

locks_namespace(lock, namespace) if {
	set_to(lock, ["lock_level"], {"CanNotDelete"})
	object.get(lock.change.after_unknown, "scope", false) == false
	object.get(namespace.change.after_unknown, "id", false) == false
	id := namespace.change.after.id
	is_string(id)
	trim_space(id) != ""
	lock.change.after.scope == id
}

deny contains msg if {
	some namespace in namespaces
	not locked(namespace)
	msg := sprintf("SB-STD-010 %s: verify a CanNotDelete lock with known scope matching the namespace ID", [namespace.address])
}

locked(namespace) if {
	some lock in locks
	locks_namespace(lock, namespace)
}
