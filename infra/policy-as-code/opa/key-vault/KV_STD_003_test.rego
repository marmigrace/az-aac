package keyvault.guardrails

import rego.v1

# Requirement KV-STD-003. Azure defaults the bypass to AzureServices, so a plan
# that leaves it out is denied.
test_kv_std_003_trusted_service_bypass_must_be_off if {
	count(denials("KV-STD-003", [vault(good_properties)])) == 0
	every properties in [
		json.patch(good_properties, [{"op": "replace", "path": "/networkAcls/bypass", "value": "AzureServices"}]),
		object.remove(good_properties, ["networkAcls"]),
	] {
		count(denials("KV-STD-003", [vault(properties)])) == 1
	}
	hidden := changed(vault_after(good_properties), {"body": {"properties": {"networkAcls": {"bypass": true}}}})
	count(denials("KV-STD-003", [hidden])) == 1
}
