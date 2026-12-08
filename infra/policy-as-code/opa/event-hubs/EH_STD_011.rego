package eventhubs.guardrails

import rego.v1

# Control EH-STD-011: reject a plan that deletes or replaces a namespace or an
# event hub. Either one destroys the events it holds. This is a requirement-level
# control, not a guardrail.
#
# To allow an approved removal, supply a data document that lists each exact
# resource address with who approved it and the change record. Keep the file
# with the change record, outside this repository, for example:
#   {"eventhubs_approved_removals": [{
#     "address": "module.eh.module.namespace.azurerm_eventhub.this[\"orders\"]",
#     "approved_by": "<approver role or name>",
#     "change": "<change record reference>"}]}
# and pass it with an extra --data argument to opa. An entry that lacks any of
# the three fields, or has a blank value, approves nothing. Remove the entry
# after the change is applied.

data_loss_types := {"azurerm_eventhub_namespace", "azurerm_eventhub"}

usable(value) if {
	is_string(value)
	trim_space(value) != ""
}

approved_removals := {entry.address |
	some entry in data.eventhubs_approved_removals
	is_object(entry)
	usable(object.get(entry, "address", null))
	usable(object.get(entry, "approved_by", null))
	usable(object.get(entry, "change", null))
}

deny contains msg if {
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type in data_loss_types
	"delete" in resource.change.actions
	not resource.address in approved_removals
	msg := sprintf("EH-STD-011 %s: the plan deletes or replaces this resource and the events it holds; remove it only with an approved exception", [resource.address])
}
