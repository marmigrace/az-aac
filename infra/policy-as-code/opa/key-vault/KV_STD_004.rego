package keyvault.guardrails

import rego.v1

# Requirement KV-STD-004: authorise access with Azure role-based access control,
# not access policies. This is a requirement-level control, not a guardrail.

deny contains msg if {
	some resource in vaults
	not set_to(resource, ["body", "properties", "enableRbacAuthorization"], {true})
	msg := sprintf("KV-STD-004 %s: Azure role-based access control must be on", [resource.address])
}
