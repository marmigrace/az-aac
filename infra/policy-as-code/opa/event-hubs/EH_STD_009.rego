package eventhubs.guardrails

import rego.v1

# Requirement EH-STD-009: put a CanNotDelete lock on the namespace.
# This is a requirement-level control, not a guardrail.
#
# A lock binds to its namespace by a resolved resource ID. On a create plan both
# IDs are unknown, so the lock's configured scope must reference that namespace's
# ID and nothing else. A function wrapped round the reference is not visible here.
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
	msg := sprintf("EH-STD-009 %s: verify a CanNotDelete lock with known scope matching the namespace ID", [namespace.address])
}

locked(namespace) if {
	some lock in locks
	locks_namespace(lock, namespace)
}

locks_namespace(lock, namespace) if {
	set_to(lock, ["lock_level"], {"CanNotDelete"})
	lock.change.after_unknown.scope == true
	namespace.change.after_unknown.id == true
	module_of(lock) == module_of(namespace)
	local := trim_prefix(namespace.address, sprintf("%s.", [module_of(namespace)]))
	references := {r | some r in configured(lock).expressions.scope.references}
	id_reference := sprintf("%s.id", [local])
	id_reference in references
	count(references - {id_reference, local, regex.replace(local, `\[[^\]]*\]$`, "")}) == 0
}

module_of(resource) := object.get(resource, "module_address", "")

# The configuration entry of a planned resource: its module's calls, then itself.
configured(resource) := entry if {
	calls := [name |
		some part in regex.find_all_string_submatch_n(`module\.([A-Za-z0-9_-]+)`, module_of(resource), -1)
		name := part[1]
	]
	path := [step | some name in calls; some step in ["module_calls", name, "module"]]
	module := object.get(input.configuration.root_module, path, {})
	local := trim_prefix(resource.address, sprintf("%s.", [module_of(resource)]))
	some entry in module.resources
	entry.address == regex.replace(local, `\[[^\]]*\]$`, "")
}
