package keyvault.guardrails

import rego.v1

# Requirement KV-STD-005. The module sends null when purge protection is off.
test_kv_std_005_purge_protection_must_be_on if {
	count(denials("KV-STD-005", [vault(good_properties)])) == 0
	every properties in [
		object.union(good_properties, {"enablePurgeProtection": null}),
		object.union(good_properties, {"enablePurgeProtection": false}),
		object.remove(good_properties, ["enablePurgeProtection"]),
	] {
		count(denials("KV-STD-005", [vault(properties)])) == 1
	}
	hidden := changed(vault_after(good_properties), {"body": {"properties": {"enablePurgeProtection": true}}})
	count(denials("KV-STD-005", [hidden])) == 1
}
