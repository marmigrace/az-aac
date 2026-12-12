package containerinstances.candidate

import rego.v1

# Evaluate only against the isolated container-instances example.
resources := [r |
	some r in input.resource_changes
	r.mode == "managed"
	r.type == "azurerm_container_group"
]

deny contains "ACI-STD-004 expected one managed resource" if {
	count(resources) != 1
}

safe(r) if {
	r.change.after.ip_address_type == "Private"
	not r.change.after_unknown.ip_address_type == true
	r.change.actions in {["create"], ["update"], ["no-op"]}
	not r.change.after_unknown == true
}

deny contains msg if {
	some r in resources
	not safe(r)
	msg := sprintf("ACI-STD-004 review deletion or unsafe ip_address_type on %s", [object.get(r, "address", "unnamed resource")])
}

deny contains "Unexpected managed resource in isolated example" if {
	some r in input.resource_changes
	r.mode == "managed"
	not r in resources
}

# Reject an incomplete plan or malformed change before trusting field checks.
readable_plan if {
	is_array(input.resource_changes)
	not input.errored == true
	not input.complete == false
	every r in input.resource_changes {
		r.mode in {"managed", "data"}
		is_string(r.type)
		is_object(r.change)
		is_object(r.change.after_unknown)
	}
}

deny contains "Incomplete, errored or malformed Terraform plan" if not readable_plan
