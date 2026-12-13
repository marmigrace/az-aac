package backup.guardrails

import rego.v1

# BAK-STD-008 and BAK-STD-009. Evaluate BAK-STD-017 separately for destructive actions.
schedule_known(change) if {
	is_object(change.after_unknown)
	every key in {"policy_type", "backup", "retention_daily"} {
		not uncertain(object.get(change.after_unknown, key, null))
	}
}

uncertain(value) if {
	walk(value, [_, true])
}

daily_profile(change) if {
	schedule_known(change)
	change.actions in {["create"], ["update"], ["no-op"]}
	change.after.policy_type == "V2"
	is_array(change.after.backup)
	count(change.after.backup) == 1
	change.after.backup[0].frequency == "Daily"
	is_array(change.after.retention_daily)
	count(change.after.retention_daily) == 1
	days := change.after.retention_daily[0].count
	is_number(days)
	days == floor(days)
	days >= 7
	days <= 365
}

deny contains msg if {
	some r in input.resource_changes
	r.mode == "managed"
	r.type == "azurerm_backup_policy_vm"
	not daily_profile(r.change)
	msg := sprintf("GR-008 %s: check the daily V2 policy, retention and any removal", [object.get(r, "address", "unknown")])
}
