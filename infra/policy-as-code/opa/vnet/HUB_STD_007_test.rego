package vnet.guardrails

import rego.v1

# Requirement HUB-STD-007: forwarded traffic is off unless a recorded path needs it.
test_hub_std_007_forwarded_traffic_denied if {
	change := {
		"address": "azurerm_virtual_network_peering.hub_to_spoke[\"a\"]",
		"mode": "managed",
		"type": "azurerm_virtual_network_peering",
		"change": {"actions": ["create"], "after": {"allow_forwarded_traffic": true}, "after_unknown": {}},
	}
	msgs := {m |
		some m in deny with input as {"resource_changes": [change]}
		startswith(m, "HUB-STD-007")
	}
	count(msgs) == 1
}

# A peering that is off passes, and one being deleted is not judged.
test_hub_std_007_off_and_deleted_pass if {
	every case in [
		{"actions": ["create"], "after": {"allow_forwarded_traffic": false}},
		{"actions": ["delete"], "after": null},
	] {
		change := {
			"address": "azurerm_virtual_network_peering.hub_to_spoke[\"a\"]",
			"mode": "managed",
			"type": "azurerm_virtual_network_peering",
			"change": {"actions": case.actions, "after": case.after, "after_unknown": {}},
		}
		msgs := {m |
			some m in deny with input as {"resource_changes": [change]}
			startswith(m, "HUB-STD-007")
		}
		count(msgs) == 0
	}
}

# A value the plan does not state as false is never a pass.
test_hub_std_007_unstated_value_denied if {
	every case in [
		{"after": {}, "unknown": {}},
		{"after": {"allow_forwarded_traffic": null}, "unknown": {}},
		{"after": {"allow_forwarded_traffic": false}, "unknown": {"allow_forwarded_traffic": true}},
	] {
		change := {
			"address": "azurerm_virtual_network_peering.hub_to_spoke[\"a\"]",
			"mode": "managed",
			"type": "azurerm_virtual_network_peering",
			"change": {"actions": ["create"], "after": case.after, "after_unknown": case.unknown},
		}
		msgs := {m |
			some m in deny with input as {"resource_changes": [change]}
			startswith(m, "HUB-STD-007")
		}
		count(msgs) == 1
	}
}
