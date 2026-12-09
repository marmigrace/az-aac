package vnet.guardrails

import rego.v1

# Requirement HUB-STD-008: gateway transit and remote gateways are off unless a
# recorded design needs them. Each attribute is its own denial.
test_hub_std_008_gateway_settings_denied if {
	every attribute in ["allow_gateway_transit", "use_remote_gateways"] {
		change := {
			"address": "azurerm_virtual_network_peering.hub_to_spoke[\"a\"]",
			"mode": "managed",
			"type": "azurerm_virtual_network_peering",
			"change": {"actions": ["create"], "after": {attribute: true}, "after_unknown": {}},
		}
		msgs := {m |
			some m in deny with input as {"resource_changes": [change]}
			startswith(m, "HUB-STD-008")
			contains(m, attribute)
		}
		count(msgs) == 1
	}
}

# Both off passes. An unknown or unstated value is not a pass.
test_hub_std_008_off_passes_and_unstated_denied if {
	off := {"allow_gateway_transit": false, "use_remote_gateways": false}
	every case in [
		{"after": off, "unknown": {}, "want": 0},
		{"after": off, "unknown": {"use_remote_gateways": true}, "want": 1},
		{"after": {"allow_gateway_transit": false}, "unknown": {}, "want": 1},
	] {
		change := {
			"address": "azurerm_virtual_network_peering.hub_to_spoke[\"a\"]",
			"mode": "managed",
			"type": "azurerm_virtual_network_peering",
			"change": {"actions": ["create"], "after": case.after, "after_unknown": case.unknown},
		}
		msgs := {m |
			some m in deny with input as {"resource_changes": [change]}
			startswith(m, "HUB-STD-008")
		}
		count(msgs) == case.want
	}
}
