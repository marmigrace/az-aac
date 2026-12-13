package aiservices.guardrails

import rego.v1

account := {
	"type": "azurerm_cognitive_account", "mode": "managed", "address": "account.test",
	"change": {"after": {"location": "exampleone"}, "after_unknown": {}},
}

denials(resources, allowed) := result if {
	result := deny with input as {"resource_changes": resources} with data.aac as {"allowedLocations": allowed}
}

test_ais_std_005_known_location if {
	count(denials([account], ["exampleone", "exampletwo"])) == 0
	count(denials([account], ["exampletwo"])) == 1
}

test_missing_or_malformed_approval if {
	every values in [[], null, "exampleone", [null], ["exampleone", "*"], ["Exampleone"]] {
		count(denials([account], values)) == 1
	}
	result := deny with input as {"resource_changes": [account], "allowedLocations": ["exampleone"]} with data.aac as {}
	count(result) == 1
}

test_incomplete_or_unknown if {
	every mask in [true, {"location": true}] {
		r := object.union(account, {"change": {"after_unknown": mask}})
		count(denials([r], ["exampleone"])) == 1
	}
	r := object.union(object.remove(account, ["change"]), {"change": {"after": {}}})
	count(denials([r], ["exampleone"])) == 1
}

test_scoped_to_planned_accounts if {
	deleted := object.union(account, {"change": {"actions": ["delete"], "after": null}})
	data_source := object.union(account, {"mode": "data"})
	other := object.union(account, {"type": "azurerm_resource_group"})
	count(denials([deleted, data_source, other], [])) == 0
}

test_missing_after_is_not_a_delete if {
	resource := object.union(object.remove(account, ["change"]), {"change": {}})
	count(denials([resource], ["exampleone"])) == 1
}

test_gr_010_null_after_requires_delete if {
	base := {"mode": "managed", "type": "azurerm_cognitive_account", "address": "test"}
	every actions in [[], ["create"], ["update"], ["no-op"], ["delete", "create"], ["create", "delete"]] {
		r := object.union(base, {"change": {"actions": actions, "after": null, "after_unknown": true}})
		some msg in deny with input as {"resource_changes": [r]}
		startswith(msg, "GR-010 ")
	}
	every removal in [{"actions": ["delete"], "after": null}, {"actions": ["delete"]}] {
		deleted := object.union(base, {"change": removal})
		found := deny with input as {"resource_changes": [deleted]}
		every msg in found {
			not startswith(msg, "GR-010 ")
		}
	}
}
