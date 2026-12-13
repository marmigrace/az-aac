package acr.guardrails

import rego.v1

test_anonymous_pull_requires_boolean_false if {
	every value in [true, null, 0, "false", "true_after_unknown", [false], {}] {
		values := object.union(good_values, {"anonymous_pull_enabled": value})
		result := deny with input as plan(values)
		count(result) == 1
		some msg in result
		startswith(msg, "ACR-STD-005 ")
	}
}

test_missing_anonymous_pull_fails if {
	result := deny with input as plan(object.remove(good_values, {"anonymous_pull_enabled"}))
	count({m | some m in result; startswith(m, "ACR-STD-005 ")}) == 1
}
