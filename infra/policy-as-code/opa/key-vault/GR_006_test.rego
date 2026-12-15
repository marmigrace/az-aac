package keyvault.guardrails

import rego.v1

# GR-006 KV-STD-005.
test_gr_006_vault_property if {
	count(denials("GR-006", [vault(good_properties)])) == 0
	every value in [false, null, 1, "true"] {
		count(denials("GR-006", [vault(object.union(good_properties, {"enablePurgeProtection": value}))])) == 1
	}
	count(denials("GR-006", [vault(object.remove(good_properties, ["enablePurgeProtection"]))])) == 1
	every hidden in [{"body": true}, {"body": {"properties": true}}, {"body": {"properties": {"enablePurgeProtection": true}}}, {"type": true}] {
		count(denials("GR-006", [changed(vault_after(good_properties), hidden)])) == 1
	}
	every untyped in [{}, {"type": "true_after_unknown"}, {"type": "${var.type}"}, {"type": "Microsoft.KeyVault/vaults"}] {
		count(denials("GR-006", [changed(untyped, {})])) == 1
	}
	count(denials("GR-006", [changed({"type": "Microsoft.KeyVault/vaults/secrets@2026-02-01"}, {})])) == 0
	base := vault(good_properties)
	missing := object.union(object.remove(base, ["change"]), {"change": {}})
	count(denials("GR-006", [missing])) > 0
	masked := object.union(base, {"change": {"after_unknown": true}})
	count(denials("GR-006", [masked])) > 0
}

test_gr_006_null_after_requires_delete if {
	base := {"mode": "managed", "type": "azapi_resource", "address": "test"}
	every actions in [[], ["create"], ["update"], ["no-op"], ["delete", "create"], ["create", "delete"]] {
		r := object.union(base, {"change": {"actions": actions, "after": null, "after_unknown": true}})
		some msg in deny with input as {"resource_changes": [r]}
		startswith(msg, "GR-006 ")
	}
	every removal in [{"actions": ["delete"], "after": null}, {"actions": ["delete"]}] {
		deleted := object.union(base, {"change": removal})
		found := deny with input as {"resource_changes": [deleted]}
		every msg in found {
			not startswith(msg, "GR-006 ")
		}
	}
}
