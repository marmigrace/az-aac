package vmscalesets.candidate

import rego.v1

model := {"type": "azurerm_orchestrated_virtual_machine_scale_set", "mode": "managed"}

result(after, unknown, actions) := findings if {
	r := object.union(model, {"change": {"after": after, "after_unknown": unknown, "actions": actions}})
	findings := deny with input as {"resource_changes": [r]}
}

good := {"encryption_at_host_enabled": true}

test_expected_value if count(result(good, {}, ["create"])) == 0

test_unsafe_value if count(result({"encryption_at_host_enabled": false}, {}, ["update"])) > 0

test_missing_value if count(result({}, {}, ["create"])) > 0

test_unknown_even_with_value if count(result(good, {"encryption_at_host_enabled": true}, ["create"])) > 0

test_replacement_requires_review if count(result(good, {}, ["delete", "create"])) > 0

test_empty_plan if {
	findings := deny with input as {"resource_changes": []}
	count(findings) > 0
}

test_unrelated_resource if {
	valid := object.union(model, {"change": {"actions": ["create"], "after": good}})
	findings := deny with input as {"resource_changes": [valid, {"mode": "managed", "type": "unrelated"}]}
	count(findings) > 0
}

test_forget if count(result(good, {}, ["forget"])) > 0

test_whole_after_unknown if count(result(good, true, ["create"])) > 0

test_reject_malformed_or_failed_plan if {
	rows := [object.union(model, {"change": {"after": good, "after_unknown": {}, "actions": ["create"]}})]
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
