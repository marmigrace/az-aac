package keyvault.guardrails

import rego.v1

# Requirement KV-STD-004.
test_kv_std_004_azure_rbac_must_be_on if {
	count(denials("KV-STD-004", [vault(good_properties)])) == 0
	every properties in [
		object.union(good_properties, {"enableRbacAuthorization": false}),
		object.remove(good_properties, ["enableRbacAuthorization"]),
	] {
		count(denials("KV-STD-004", [vault(properties)])) == 1
	}
	hidden := changed(vault_after(good_properties), {"body": {"properties": {"enableRbacAuthorization": true}}})
	count(denials("KV-STD-004", [hidden])) == 1
}
