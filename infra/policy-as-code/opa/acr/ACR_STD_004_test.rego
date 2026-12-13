package acr.guardrails

import rego.v1

test_admin_migration_preserves_both_ids if {
	every value in [true, null, 0, "false", "true_after_unknown", [false], {}] {
		values := object.union(good_values, {"admin_enabled": value})
		result := deny with input as plan(values)
		count(result) == 2
		some legacy in result
		startswith(legacy, "GR-002 ")
		some identity in result
		startswith(identity, "ACR-STD-004 ")
	}
}

test_missing_admin_fails_both_ids if {
	result := deny with input as plan(object.remove(good_values, {"admin_enabled"}))
	count({m | some m in result; startswith(m, "GR-002 ")}) == 1
	count({m | some m in result; startswith(m, "ACR-STD-004 ")}) == 1
}
