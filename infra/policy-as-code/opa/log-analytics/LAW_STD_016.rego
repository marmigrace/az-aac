package loganalytics.guardrails

import rego.v1

# Requirement LAW-STD-016: put a CanNotDelete lock on the workspace.
# This is a requirement-level control, not a guardrail. The plan holds the lock
# as a separate azapi_resource beside the workspace, in the same module. Its
# parent is not known until apply, so the control matches by module address.
# A lock outside that module is not matched.

module_of(resource) := trim_suffix(resource.address, ".azapi_resource.this")

locked(workspace) if {
	some lock in of_type("microsoft.authorization/locks@")
	startswith(lock.address, concat("", [module_of(workspace), ".azapi_resource.lock"]))
	set_to(lock, ["body", "properties", "level"], {"CanNotDelete"})
}

deny contains msg if {
	some resource in workspaces
	not locked(resource)
	msg := sprintf("LAW-STD-016 %s: the workspace needs a CanNotDelete lock", [resource.address])
}
