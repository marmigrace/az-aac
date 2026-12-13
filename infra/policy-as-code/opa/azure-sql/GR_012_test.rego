package azuresql.guardrails

import rego.v1

server(state, mask) := {
	"type": "azurerm_mssql_server", "mode": "managed", "address": "server.test",
	"change": {"after": state, "after_unknown": mask},
}

good := {"express_vulnerability_assessment_enabled": true}

test_sql_std_007_explicit_true if {
	result := deny with input as {"resource_changes": [server(good, {})]}
	count(result) == 0
	every bad in [false, null, 1, "true"] {
		state := {"express_vulnerability_assessment_enabled": bad}
		failures := deny with input as {"resource_changes": [server(state, {})]}
		count(failures) == 1
	}
}

test_drift_is_reported_even_on_repair if {
	every observed in [null, {}, {"express_vulnerability_assessment_enabled": false}] {
		result := deny with input as {"resource_changes": [server(good, {})], "resource_drift": [server(observed, {})]}
		count(result) == 1
	}
	result := deny with input as {"resource_changes": [server(good, {})], "resource_drift": [server(good, {})]}
	count(result) == 0
}

test_assessment_unknown if {
	every mask in [true, {"express_vulnerability_assessment_enabled": true}] {
		result := deny with input as {"resource_changes": [server(good, mask)]}
		count(result) == 1
	}
}

test_expected_delete_and_other_types if {
	other := object.union(server({}, {}), {"type": "azurerm_mssql_database"})
	deleted := object.union(server(null, {}), {"change": {"actions": ["delete"], "after": null}})
	result := deny with input as {"resource_changes": [deleted, other], "resource_drift": [other]}
	count(result) == 0
}

test_gr_012_null_after_requires_delete if {
	base := {"mode": "managed", "type": "azurerm_mssql_server", "address": "test"}
	every actions in [[], ["create"], ["update"], ["no-op"], ["delete", "create"], ["create", "delete"]] {
		r := object.union(base, {"change": {"actions": actions, "after": null, "after_unknown": true}})
		some msg in deny with input as {"resource_changes": [r]}
		startswith(msg, "GR-012 ")
	}
	every removal in [{"actions": ["delete"], "after": null}, {"actions": ["delete"]}] {
		deleted := object.union(base, {"change": removal})
		found := deny with input as {"resource_changes": [deleted]}
		every msg in found {
			not startswith(msg, "GR-012 ")
		}
	}
}
