package blobstorage.guardrails

import rego.v1

# Requirement BLOB-STD-006.

test_blob_std_006_lock_in_another_module_is_denied if {
	lock := {
		"address": "module.other.azurerm_management_lock.this[0]",
		"module_address": "module.other",
		"mode": "managed",
		"type": "azurerm_management_lock",
		"change": {"after": {"lock_level": "CanNotDelete"}, "after_unknown": {"scope": true}},
	}
	in_module := object.union(account(good_account), {"module_address": "module.blob"})
	count(denials("BLOB-STD-006", [in_module, lock])) == 1
}

test_blob_std_006_read_only_lock_is_denied if {
	lock := {
		"address": "module.blob.azurerm_management_lock.this[0]",
		"module_address": "module.blob",
		"mode": "managed",
		"type": "azurerm_management_lock",
		"change": {"after": {"lock_level": "ReadOnly"}, "after_unknown": {"scope": true}},
	}
	in_module := object.union(account(good_account), {"module_address": "module.blob"})
	count(denials("BLOB-STD-006", [in_module, lock])) == 1
}

test_blob_std_006_lock_with_unknown_scope_in_same_module_passes if {
	lock := {
		"address": "module.blob.azurerm_management_lock.this[0]",
		"module_address": "module.blob",
		"mode": "managed",
		"type": "azurerm_management_lock",
		"change": {"after": {"lock_level": "CanNotDelete"}, "after_unknown": {"scope": true}},
	}
	in_module := object.union(account(good_account), {"module_address": "module.blob"})
	count(denials("BLOB-STD-006", [in_module, lock])) == 0
}

test_blob_std_006_no_lock_is_denied if {
	count(denials("BLOB-STD-006", [account(good_account)])) == 1
}
