package backup.candidate

import rego.v1

daily(days) := {"instant_restore_retention_days": 2, "id": "policy", "retention_daily": [{"count": days}], "backup": [{"frequency": "Daily"}], "policy_type": "V2"}
existing := {"protection_state": "Protected", "source_vm_id": "vm", "backup_policy_id": "policy"}
active := {"after_unknown": {}, "actions": ["no-op"], "before": existing, "after": existing}
initial := {"actions": ["create"], "before": null, "after": {"protection_state": "Protected", "source_vm_id": "vm"}, "after_unknown": {"backup_policy_id": true}}
change := {"after_unknown": {}, "actions": ["update"], "before": daily(30), "after": daily(31)}

result(policy, item) := findings if {
	plan := {"resource_changes": [
		{"mode": "managed", "type": "azurerm_backup_policy_vm", "change": object.union({"after_unknown": {}}, policy)},
		{"mode": "managed", "type": "azurerm_backup_protected_vm", "change": object.union({"after_unknown": {}}, item)},
	]}
	findings := deny with input as plan
}

test_initial_minimum if {
	count(result({"actions": ["create"], "before": null, "after": daily(7)}, initial)) == 0
}

test_retention_extension if count(result(change, active)) == 0

test_retention_reduction if {
	count(result(object.union(change, {"after": daily(29)}), active)) > 0
}

test_missing_original if {
	count(result(object.union(change, {"before": null}), active)) > 0
}

test_unknown_count if {
	count(result(object.union(change, {"after_unknown": {"retention_daily": [{"count": true}]}}), active)) > 0
}

test_replacement if {
	count(result(object.union(change, {"actions": ["create", "delete"]}), active)) > 0
}

test_stop if {
	count(result(change, {"actions": ["update"], "after": {"protection_state": "ProtectionStopped"}})) > 0
}

test_delete if {
	count(result(change, {"actions": ["delete"], "after": null})) > 0
}

test_empty_plan if {
	findings := deny with input as {"resource_changes": []}
	count(findings) > 0
}

test_snapshot_reduction if {
	before := object.union(daily(30), {"instant_restore_retention_days": 3})
	count(result(object.union(change, {"before": before}), active)) > 0
}

test_drifted_retention if {
	before := object.union(daily(30), {"retention_weekly": [{"count": 20}]})
	count(result(object.union(change, {"before": before}), active)) > 0
}

test_rebinding if {
	item := {"actions": ["update"], "before": existing, "after": object.union(existing, {"backup_policy_id": "different"})}
	count(result(change, item)) > 0
}

test_new_source if {
	item := {"actions": ["update"], "before": existing, "after": object.union(existing, {"source_vm_id": "other"})}
	count(result(change, item)) > 0
}

test_unknown_policy_fields if {
	every field in [{"backup": [true]}, {"backup": [{"frequency": true}]}, {"policy_type": true}, {"retention_daily": [true]}, {"retention_monthly": true}, true] {
		count(result(object.union(change, {"after_unknown": field}), active)) > 0
	}
}

test_unexpected_third_resource if {
	plan := {"resource_changes": [
		{"mode": "managed", "type": "azurerm_backup_policy_vm", "change": change},
		{"mode": "managed", "type": "azurerm_backup_protected_vm", "change": active},
		{"mode": "managed", "type": "unrelated"},
	]}
	findings := deny with input as plan
	count(findings) > 0
}

test_reject_malformed_or_failed_plan if {
	rows := [{"mode": "managed", "type": "azurerm_backup_policy_vm", "change": change}, {"mode": "managed", "type": "azurerm_backup_protected_vm", "change": active}]
	every plan in [
		{"resource_changes": rows, "errored": true},
		{"resource_changes": rows, "complete": false},
		{"resource_changes": array.concat(rows, [null])},
		{"resource_changes": {"only": rows[0]}},
		{"resource_changes": array.concat(rows, [{"mode": "managed"}])},
	] {
		findings := deny with input as plan
		count(findings) > 0
	}
}
