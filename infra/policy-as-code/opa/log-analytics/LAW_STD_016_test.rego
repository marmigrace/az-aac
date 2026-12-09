package loganalytics.guardrails

import rego.v1

# Requirement LAW-STD-016. The lock is a child of the workspace in the same module.
lock(level) := object.union(
	changed({"type": "Microsoft.Authorization/locks@2020-05-01", "body": {"properties": {"level": level}}}, {}),
	{"address": "module.law.module.workspace.azapi_resource.lock[0]"},
)

test_law_std_016_can_not_delete_lock_passes if {
	count(denials("LAW-STD-016", [workspace(good_properties), lock("CanNotDelete")])) == 0
}

test_law_std_016_workspace_without_lock_is_denied if {
	count(denials("LAW-STD-016", [workspace(good_properties)])) == 1
}

test_law_std_016_read_only_lock_is_denied if {
	count(denials("LAW-STD-016", [workspace(good_properties), lock("ReadOnly")])) == 1
}
