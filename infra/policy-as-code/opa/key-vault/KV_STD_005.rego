package keyvault.guardrails

import rego.v1

# Requirement KV-STD-005: turn on purge protection. This is a requirement-level
# control, not a guardrail. The standard excepts a throwaway test vault; no
# exception route is built here, so such a plan is denied.

deny contains msg if {
	some resource in vaults
	not set_to(resource, ["body", "properties", "enablePurgeProtection"], {true})
	msg := sprintf("KV-STD-005 %s: purge protection must be on", [resource.address])
}
