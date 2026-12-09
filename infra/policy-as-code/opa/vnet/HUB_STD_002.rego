package vnet.guardrails

import rego.v1

# Requirement HUB-STD-002, the part a plan can show: virtual network access is
# on for each peering. Whether a peering exists in both directions is not
# checked here. This is a requirement-level control, not a guardrail. Helpers
# come from HUB_STD_007.rego.

deny contains msg if {
	some change in peerings
	not peering_value_is(change, "allow_virtual_network_access", true)
	msg := sprintf("HUB-STD-002 %s: allow_virtual_network_access must be true", [change.address])
}
