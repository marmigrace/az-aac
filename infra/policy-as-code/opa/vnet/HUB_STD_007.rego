package vnet.guardrails

import rego.v1

# Requirement HUB-STD-007: turn off forwarded traffic on a peering.
# This is a requirement-level control, not a guardrail. The standard allows a
# recorded path to need it; no exception route is built here, so such a plan
# is denied.

peerings contains change if {
	some change in input.resource_changes
	change.mode == "managed"
	change.type == "azurerm_virtual_network_peering"
	change.change.actions != ["delete"]
}

peering_unknown(change, attribute) if object.get(change.change.after_unknown, attribute, false) == true

# True only when the plan states the value and it is the wanted one.
peering_value_is(change, attribute, wanted) if {
	not peering_unknown(change, attribute)
	object.get(change.change.after, attribute, null) == wanted
}

deny contains msg if {
	some change in peerings
	not peering_value_is(change, "allow_forwarded_traffic", false)
	msg := sprintf("HUB-STD-007 %s: allow_forwarded_traffic must be false", [change.address])
}
