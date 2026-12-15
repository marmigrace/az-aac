package virtualmachines.guardrails

import rego.v1

# VM-STD-014. This example uses a specific Marketplace family.
image_unknown(change) if {
	walk(change.after_unknown.source_image_reference, [_, true])
}

pinned_image(change) if {
	is_object(change.after_unknown)
	not image_unknown(change)
	change.actions in {["create"], ["update"], ["no-op"]}
	images := change.after.source_image_reference
	is_array(images)
	count(images) == 1
	image := images[0]
	image.publisher == "Canonical"
	image.offer == "0001-com-ubuntu-server-jammy"
	image.sku == "22_04-lts-gen2"
	regex.match("^22[.]04[.][0-9]+$", image.version)
}

deny contains msg if {
	some r in input.resource_changes
	r.mode == "managed"
	r.type == "azurerm_linux_virtual_machine"
	not pinned_image(r.change)
	msg := sprintf("GR-009 %s: review the Linux image family, numeric pin and any replacement", [object.get(r, "address", "unknown")])
}
