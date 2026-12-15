package keyvault.guardrails

import rego.v1

# GR-006 KV-STD-005.
# The requirement rule checks this same property. Count one setting.
deny contains msg if {
	some resource in vaults
	known_arm_type(resource)
	not set_to(resource, ["body", "properties", "enablePurgeProtection"], {true})
	msg := sprintf("GR-006 %s: Enable Key Vault purge protection.", [object.get(resource, "address", "unknown")])
}

deny contains msg if {
	some resource in identity_azapi_resources
	not known_arm_type(resource)
	msg := sprintf("GR-006 %s: cannot confirm AzAPI type", [object.get(resource, "address", "unknown")])
}
