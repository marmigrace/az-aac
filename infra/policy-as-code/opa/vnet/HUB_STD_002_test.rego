package vnet.guardrails

import rego.v1

# Requirement HUB-STD-002: a peering carries virtual network traffic only when
# allow_virtual_network_access is true. Unstated or unknown is not a pass.
test_hub_std_002_virtual_network_access_must_be_on if {
	every case in [
		{"after": {"allow_virtual_network_access": true}, "unknown": {}, "want": 0},
		{"after": {"allow_virtual_network_access": false}, "unknown": {}, "want": 1},
		{"after": {}, "unknown": {}, "want": 1},
		{"after": {"allow_virtual_network_access": true}, "unknown": {"allow_virtual_network_access": true}, "want": 1},
	] {
		change := {
			"address": "azurerm_virtual_network_peering.spoke_to_hub[\"a\"]",
			"mode": "managed",
			"type": "azurerm_virtual_network_peering",
			"change": {"actions": ["create"], "after": case.after, "after_unknown": case.unknown},
		}
		msgs := {m |
			some m in deny with input as {"resource_changes": [change]}
			startswith(m, "HUB-STD-002")
		}
		count(msgs) == case.want
	}
}
