package containerapps.guardrails

import rego.v1

delete_only(change) if {
	change.actions == ["delete"]
	object.get(change, "after", null) == null
}

# GR-011 ACR-REQ-016. Reject unknown images even if a placeholder looks approved.
known_images(mask) if {
	is_object(mask)
	blocks := object.get(mask, "template", [])
	is_array(blocks)
	every block in blocks {
		is_object(block)
		object.get(block, "init_container", []) == []
		containers := object.get(block, "container", [])
		is_array(containers)
		every item in containers {
			is_object(item)
			object.get(item, "image", false) == false
		}
	}
}

approved(change) if {
	allowed := data.aac.approvedImages
	is_array(allowed)
	every ref in allowed {
		regex.match("^[a-z0-9][a-z0-9-]{3,61}[a-z0-9][.]azurecr[.]io/[a-z0-9]+([._/-][a-z0-9]+)*@sha256:[0-9a-f]{64}$", ref)
		(count(split(ref, "@")[0]) - count(split(ref, "/")[0])) - 1 <= 200
	}
	known_images(object.get(change, "after_unknown", {}))
	is_array(change.after.template)
	count(change.after.template) == 1
	block := change.after.template[0]
	object.get(block, "init_container", []) == []
	is_array(block.container)
	count(block.container) > 0
	every item in block.container {
		item.image in allowed
	}
}

deny contains msg if {
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type == "azurerm_container_app"
	not delete_only(resource.change)
	not approved(resource.change)
	msg := sprintf("GR-011 %s: require approved digests for every container in the supported template", [object.get(resource, "address", "unknown")])
}
