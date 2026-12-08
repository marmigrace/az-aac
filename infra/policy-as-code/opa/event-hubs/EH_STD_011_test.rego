package eventhubs.guardrails

import rego.v1

# Control EH-STD-011.

removal(type, address, actions) := {
	"address": address,
	"mode": "managed",
	"type": type,
	"change": {"actions": actions, "before": {}, "after": null, "after_unknown": {}},
}

test_eh_std_011_delete_and_replace_are_denied if {
	every actions in [["delete"], ["delete", "create"], ["create", "delete"]] {
		every type in ["azurerm_eventhub_namespace", "azurerm_eventhub"] {
			count(denials("EH-STD-011", [removal(type, "module.eh.x.this", actions)])) == 1
		}
	}
}

test_eh_std_011_create_update_and_other_types_pass if {
	every actions in [["create"], ["update"], ["no-op"], ["read"]] {
		count(denials("EH-STD-011", [removal("azurerm_eventhub_namespace", "module.eh.x.this", actions)])) == 0
	}
	count(denials("EH-STD-011", [removal("azurerm_eventhub_consumer_group", "module.eh.g.this", ["delete"])])) == 0
}

test_eh_std_011_data_sources_are_ignored if {
	data_source := object.union(removal("azurerm_eventhub_namespace", "data.x", ["delete"]), {"mode": "data"})
	count(denials("EH-STD-011", [data_source])) == 0
}

approval(address) := {"address": address, "approved_by": "approver role", "change": "CHG-0000"}

test_eh_std_011_approved_address_passes if {
	plan := [
		removal("azurerm_eventhub", "module.eh.hub.this[\"a\"]", ["delete"]),
		removal("azurerm_eventhub", "module.eh.hub.this[\"b\"]", ["delete"]),
	]
	result := deny with input as {"resource_changes": plan}
		with data.eventhubs_approved_removals as [approval("module.eh.hub.this[\"a\"]")]
	messages := {m | some m in result; startswith(m, "EH-STD-011")}
	count(messages) == 1
	contains(concat("", messages), "this[\"b\"]")
}

test_eh_std_011_incomplete_or_blank_entries_approve_nothing if {
	address := "module.eh.hub.this[\"a\"]"
	plan := [removal("azurerm_eventhub", address, ["delete"])]
	every entry in [
		{"address": address, "change": "CHG-0000"},
		{"address": address, "approved_by": "approver role"},
		{"approved_by": "approver role", "change": "CHG-0000"},
		{"address": address, "approved_by": "", "change": "CHG-0000"},
		{"address": address, "approved_by": "approver role", "change": "   "},
		{"address": address, "approved_by": 1, "change": "CHG-0000"},
		address,
	] {
		result := deny with input as {"resource_changes": plan}
			with data.eventhubs_approved_removals as [entry]
		count({m | some m in result; startswith(m, "EH-STD-011")}) == 1
	}
}
