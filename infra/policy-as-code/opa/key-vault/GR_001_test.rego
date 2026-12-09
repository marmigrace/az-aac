package keyvault.guardrails

import rego.v1

# Shared by the Key Vault test files.
good_tags := {"cost_centre": "shared", "owner": "team", "environment": "test", "data_classification": "internal"}

good_properties := {
	"publicNetworkAccess": "Disabled",
	"networkAcls": {"bypass": "None", "defaultAction": "Deny"},
	"enableRbacAuthorization": true,
	"enablePurgeProtection": true,
}

vault_after(properties) := {"type": "Microsoft.KeyVault/vaults@2026-02-01", "body": {"properties": properties}, "tags": good_tags}

changed(after, unknown) := {
	"address": "module.kv.module.vault.azapi_resource.this",
	"mode": "managed",
	"type": "azapi_resource",
	"change": {"after": after, "after_unknown": unknown},
}

vault(properties) := changed(vault_after(properties), {})

denials(prefix, resources) := {msg |
	some msg in deny with input as {"resource_changes": resources}
	startswith(msg, prefix)
}

# GR-001: public network access must be explicitly disabled, and a value the plan
# cannot show is never a pass.
test_gr_001_public_network_access_must_be_disabled if {
	count(denials("GR-001", [vault(good_properties)])) == 0
	every properties in [
		object.union(good_properties, {"publicNetworkAccess": "Enabled"}),
		object.union(good_properties, {"publicNetworkAccess": "SecuredByPerimeter"}),
		object.remove(good_properties, ["publicNetworkAccess"]),
	] {
		count(denials("GR-001", [vault(properties)])) == 1
	}
	every unknown in [
		{"body": true},
		{"body": {"properties": true}},
		{"body": {"properties": {"publicNetworkAccess": true}}},
	] {
		count(denials("GR-001", [changed(vault_after(good_properties), unknown)])) == 1
	}
	count(denials("GR-001", [changed({"body": {}}, {"type": true})])) == 1
	count(denials("GR-001", [changed(null, {})])) == 0
	count(denials("GR-001", [changed({"type": "Microsoft.KeyVault/vaults/secrets@2026-02-01"}, {})])) == 0
}
