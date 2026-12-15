package backup.guardrails

import rego.v1

base := {"policy_type": "V2", "backup": [{"frequency": "Daily"}], "retention_daily": [{"count": 30}]}

outcome(fields, markers, actions) := count(findings) if {
	r := {"type": "azurerm_backup_policy_vm", "mode": "managed", "change": {"actions": actions, "after": fields, "after_unknown": markers}}
	findings := deny with input as {"resource_changes": [r]}
}

test_gr_008_retention if {
	every n in [7, 30, 365] {
		outcome(object.union(base, {"retention_daily": [{"count": n}]}), {}, ["create"]) == 0
	}
	every n in [6, 366, 7.5, "30", null, false] {
		outcome(object.union(base, {"retention_daily": [{"count": n}]}), {}, ["update"]) == 1
	}
}

test_gr_008_schedule if {
	every fields in [{"policy_type": "V1"}, {"backup": [{"frequency": "Weekly"}]}, {"backup": []}, {"retention_daily": [{"count": 7}, {"count": 8}]}] {
		outcome(object.union(base, fields), {}, ["create"]) == 1
	}
	outcome(object.remove(base, ["backup"]), {}, ["create"]) == 1
	outcome(null, {}, ["delete"]) == 1
	outcome(base, {}, ["create", "delete"]) == 1
}

test_gr_008_unknowns if {
	every markers in [true, {"policy_type": true}, {"backup": true}, {"backup": [true]}, {"backup": [{"frequency": true}]}, {"retention_daily": [{"count": true}]}] {
		outcome(base, markers, ["no-op"]) == 1
	}
}
