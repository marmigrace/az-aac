package keyvault.guardrails

import rego.v1

# Requirement KV-STD-003: turn off the trusted Microsoft services firewall bypass.
# This is a requirement-level control, not a guardrail. The standard allows an
# approved exception; no exception route is built here.

deny contains msg if {
	some resource in vaults
	not set_to(resource, ["body", "properties", "networkAcls", "bypass"], {"None"})
	msg := sprintf("KV-STD-003 %s: the trusted Microsoft services bypass must be None", [resource.address])
}
