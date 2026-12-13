package blobstorage.guardrails

import rego.v1

# GR-004 BLOB-STD-002.
test_gr_004_explicit_identity_flags if {
	kind := "azurerm_storage_account"
	valid := {"shared_access_key_enabled": false, "allow_nested_items_to_be_public": false}
	count(denials("GR-004", [change(kind, valid)])) == 0
	every field in object.keys(valid) {
		count(denials("GR-004", [change(kind, object.remove(valid, [field]))])) == 1
		count(denials("GR-004", [changed(kind, valid, {field: true})])) == 1
		every value in [true, null, 0, "false"] {
			bad := object.union(valid, {field: value})
			count(denials("GR-004", [change(kind, bad)])) == 1
		}
	}
	count(denials("GR-004", [object.union(change(kind, {}), {"mode": "data"})])) == 0
	base := change(kind, valid)
	missing := object.union(object.remove(base, ["change"]), {"change": {}})
	count(denials("GR-004", [missing])) > 0
	masked := object.union(base, {"change": {"after_unknown": true}})
	count(denials("GR-004", [masked])) > 0
}

test_gr_004_null_after_requires_delete if {
	base := {"mode": "managed", "type": "azurerm_storage_account", "address": "test"}
	every actions in [[], ["create"], ["update"], ["no-op"], ["delete", "create"], ["create", "delete"]] {
		r := object.union(base, {"change": {"actions": actions, "after": null, "after_unknown": true}})
		some msg in deny with input as {"resource_changes": [r]}
		startswith(msg, "GR-004 ")
	}
	every removal in [{"actions": ["delete"], "after": null}, {"actions": ["delete"]}] {
		deleted := object.union(base, {"change": removal})
		found := deny with input as {"resource_changes": [deleted]}
		every msg in found {
			not startswith(msg, "GR-004 ")
		}
	}
}
