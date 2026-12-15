package backup.candidate

import rego.v1

# Evaluate only the isolated daily policy and its binding. Never infer approval.
policies := [r |
	some r in input.resource_changes
	r.mode == "managed"
	r.type == "azurerm_backup_policy_vm"
]

bindings := [r |
	some r in input.resource_changes
	r.mode == "managed"
	r.type == "azurerm_backup_protected_vm"
]

deny contains "BAK-STD-017 expected one policy and one protected VM" if {
	count(policies) != 1
}

deny contains "BAK-STD-017 expected one policy and one protected VM" if {
	count(bindings) != 1
}

nondecreasing(c) if {
	c.actions == ["create"]
	c.before == null
}

nondecreasing(c) if {
	daily_only(c.before)
	is_number(c.before.instant_restore_retention_days)
	c.before.instant_restore_retention_days <= 2
	c.actions in {["update"], ["no-op"]}
	old := c.before.retention_daily[0].count
	is_number(old)
	c.after.retention_daily[0].count >= old
}

daily_only(policy) if {
	policy.policy_type == "V2"
	policy.backup[0].frequency == "Daily"
	every key in {"retention_weekly", "retention_monthly", "retention_yearly", "tiering_policy"} {
		object.get(policy, key, null) in {null, []}
	}
}

unknown_retention(c) if {
	some key in {"policy_type", "backup", "instant_restore_retention_days", "retention_daily", "retention_weekly", "retention_monthly", "retention_yearly", "tiering_policy"}
	walk(c.after_unknown[key], [_, true])
}

safe_policy(c) if {
	daily_only(c.after)
	c.after.instant_restore_retention_days == 2
	not c.after_unknown == true
	not unknown_retention(c)
	days := c.after.retention_daily[0].count
	is_number(days)
	days >= 7
	days <= 365
	days == floor(days)
	nondecreasing(c)
}

deny contains "BAK-STD-017 inspect replacement, reduction or unknown daily policy" if {
	some r in policies
	not safe_policy(object.get(r, "change", null))
}

binding_unchanged(c) if {
	c.actions == ["create"]
	c.before == null
	c.after_unknown.backup_policy_id == true
	policies[0].change.actions == ["create"]
}

binding_unchanged(c) if {
	c.actions in {["update"], ["no-op"]}
	not c.after_unknown.backup_policy_id == true
	is_string(c.after.backup_policy_id)
	c.after.backup_policy_id != ""
	c.before.backup_policy_id == c.after.backup_policy_id
	c.before.source_vm_id == c.after.source_vm_id
	c.after.backup_policy_id == policies[0].change.after.id
}

safe_binding(c) if {
	binding_unchanged(c)
	is_string(c.after.source_vm_id)
	c.after.source_vm_id != ""
	not c.after_unknown == true
	not c.after_unknown.source_vm_id == true
	c.after.protection_state == "Protected"
	not c.after_unknown.protection_state == true
}

deny contains "BAK-STD-017 review removal, replacement or loss of protection" if {
	some r in bindings
	not safe_binding(object.get(r, "change", null))
}

deny contains "BAK-STD-017 unexpected managed resource" if {
	some r in input.resource_changes
	r.mode == "managed"
	not r.type in {"azurerm_backup_policy_vm", "azurerm_backup_protected_vm"}
}

# Reject an incomplete plan or malformed change before trusting field checks.
readable_plan if {
	is_array(input.resource_changes)
	not input.errored == true
	not input.complete == false
	every r in input.resource_changes {
		r.mode in {"managed", "data"}
		is_string(r.type)
		is_object(r.change)
		is_object(r.change.after_unknown)
	}
}

deny contains "Incomplete, errored or malformed Terraform plan" if not readable_plan
