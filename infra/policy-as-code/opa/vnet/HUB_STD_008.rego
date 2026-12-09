package vnet.guardrails

import rego.v1

# Requirement HUB-STD-008: turn off gateway transit and remote gateways on a
# peering. This is a requirement-level control, not a guardrail. The standard
# allows a recorded design to need them; no exception route is built here, so
# such a plan is denied. Helpers come from HUB_STD_007.rego.

deny contains msg if {
	some change in peerings
	some attribute in {"allow_gateway_transit", "use_remote_gateways"}
	not peering_value_is(change, attribute, false)
	msg := sprintf("HUB-STD-008 %s: %s must be false", [change.address, attribute])
}
