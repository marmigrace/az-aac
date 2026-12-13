package servicebus.guardrails

import rego.v1

test_sb_std_010_requires_a_known_namespace_lock if {
	target := namespace(object.union(good_namespace, {"id": "/one"}))
	valid := {"scope": "/one", "lock_level": "CanNotDelete"}
	kind := "azurerm_management_lock"
	count(denials("SB-STD-010", [target, change(kind, valid)])) == 0
	count(denials("SB-STD-010", [target])) == 1
	every invalid in [
		change(kind, null),
		change(kind, {"scope": "/other", "lock_level": "CanNotDelete"}),
		change(kind, {"scope": "/one", "lock_level": "ReadOnly"}),
		changed(kind, valid, {"scope": true}),
		changed(kind, valid, {"lock_level": true}),
	] {
		count(denials("SB-STD-010", [target, invalid])) == 1
	}
}

test_sb_std_010_cannot_infer_approval_from_tags if {
	target := namespace({"tags": {"environment": "test", "exception": "approved"}})
	count(denials("SB-STD-010", [target])) == 1
}
