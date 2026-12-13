package virtualmachines.guardrails

import rego.v1

approved := {"publisher": "Canonical", "offer": "0001-com-ubuntu-server-jammy", "sku": "22_04-lts-gen2", "version": "22.04.202501010"}

image_findings(images, markers, actions) := count(findings) if {
	r := {"type": "azurerm_linux_virtual_machine", "mode": "managed", "change": {"actions": actions, "after": {"source_image_reference": images}, "after_unknown": markers}}
	findings := deny with input as {"resource_changes": [r]}
}

test_gr_009_image if {
	image_findings([approved], {}, ["create"]) == 0
	every fields in [{"publisher": "other"}, {"offer": "other"}, {"sku": "other"}, {"version": "latest"}, {"version": null}, {"version": "22.04."}, {"version": "22.04.9x"}, {"version": "22.04.9.0"}] {
		image_findings([object.union(approved, fields)], {}, ["update"]) == 1
	}
	every images in [null, [], [approved, approved], [object.remove(approved, ["version"])]] {
		image_findings(images, {}, ["no-op"]) == 1
	}
	image_findings([approved], {}, ["delete", "create"]) == 1
}

test_gr_009_unknown_image if {
	every markers in [true, {"source_image_reference": true}, {"source_image_reference": [true]}, {"source_image_reference": [{"version": true}]}] {
		image_findings([approved], markers, ["create"]) == 1
	}
}
