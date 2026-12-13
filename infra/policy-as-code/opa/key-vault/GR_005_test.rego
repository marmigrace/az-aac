package keyvault.guardrails

import rego.v1

# GR-005 KV-STD-004.
test_gr_005_vault_property if {
	count(denials("GR-005", [vault(good_properties)])) == 0
	every value in [false, null, 1, "true"] {
		count(denials("GR-005", [vault(object.union(good_properties, {"enableRbacAuthorization": value}))])) == 1
	}
	count(denials("GR-005", [vault(object.remove(good_properties, ["enableRbacAuthorization"]))])) == 1
	every hidden in [{"body": true}, {"body": {"properties": true}}, {"body": {"properties": {"enableRbacAuthorization": true}}}, {"type": true}] {
		count(denials("GR-005", [changed(vault_after(good_properties), hidden)])) == 1
	}
	every untyped in [{}, {"type": "true_after_unknown"}, {"type": "${var.type}"}, {"type": "Microsoft.KeyVault/vaults"}] {
		count(denials("GR-005", [changed(untyped, {})])) == 1
	}
	count(denials("GR-005", [changed({"type": "Microsoft.KeyVault/vaults/secrets@2026-02-01"}, {})])) == 0
	base := vault(good_properties)
	missing := object.union(object.remove(base, ["change"]), {"change": {}})
	count(denials("GR-005", [missing])) > 0
	masked := object.union(base, {"change": {"after_unknown": true}})
	count(denials("GR-005", [masked])) > 0
}

test_gr_005_null_after_requires_delete if {
	base := {"mode": "managed", "type": "azapi_resource", "address": "test"}
	every actions in [[], ["create"], ["update"], ["no-op"], ["delete", "create"], ["create", "delete"]] {
		r := object.union(base, {"change": {"actions": actions, "after": null, "after_unknown": true}})
		some msg in deny with input as {"resource_changes": [r]}
		startswith(msg, "GR-005 ")
	}
	every removal in [{"actions": ["delete"], "after": null}, {"actions": ["delete"]}] {
		deleted := object.union(base, {"change": removal})
		found := deny with input as {"resource_changes": [deleted]}
		every msg in found {
			not startswith(msg, "GR-005 ")
		}
	}
}
