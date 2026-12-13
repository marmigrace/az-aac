package containerapps.guardrails

import rego.v1

image := "approved.azurecr.io/apps/demo@sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
other_image := replace(image, "demo", "other")
primary := {"image": image}

app(template, mask) := {
	"type": "azurerm_container_app", "mode": "managed", "address": "app.test",
	"change": {"after": {"template": template}, "after_unknown": mask},
}

denials(resource, approved) := result if {
	result := deny with input as {"resource_changes": [resource]} with data.aac as {"approvedImages": approved}
}

test_acr_req_016_all_images_must_match if {
	release := app([{"container": [primary, {"image": other_image}]}], {})
	count(denials(release, [other_image, image])) == 0
	count(denials(release, [image])) == 1
}

test_missing_approval_or_invalid_images if {
	resource := app([{"container": [primary]}], {})
	every approved in [[], [null], image, [image, "unapproved:latest"], [other_image]] {
		count(denials(resource, approved)) == 1
	}
	result := deny with input as {"resource_changes": [resource], "approvedImages": [image]} with data.aac as {}
	count(result) == 1
	every bad in [upper(image), concat("", [image, "a"]), replace(image, "demo@", "demo:latest@"), "demo:latest"] {
		count(denials(app([{"container": [{"image": bad}]}], {}), [bad])) == 1
	}
}

test_unknown_or_missing_image if {
	template := {"container": [primary]}
	known_mask := {"template": [{"container": [{"name": true}], "init_container": []}]}
	count(denials(app([template], known_mask), [image])) == 0
	every mask in [
		true, {"template": true}, {"template": [true]}, {"template": [{"container": true}]},
		{"template": [{"container": [{"image": true}]}]}, {"template": [{"init_container": true}]},
	] {
		count(denials(app([template], mask), [image])) == 1
	}
	every blocks in [
		[], [template, template], [{"container": []}], [{"container": [primary, {}]}],
		[{"container": [primary], "init_container": [primary]}],
	] {
		count(denials(app(blocks, {}), [image])) == 1
	}
}

test_scope if {
	resource := app([], {})
	every patch in [{"type": "azurerm_container_app_environment"}, {"mode": "data"}, {"change": {"actions": ["delete"], "after": null}}] {
		count(denials(object.union(resource, patch), [])) == 0
	}
}

test_reject_overlong_repository_with_registry_like_segment if {
	repo := concat("", [concat("", ["a" | some i in numbers.range(1, 190); i > 0]), ".azurecr.io/other"])
	image_ref := replace(image, "apps/demo", repo)
	resource := app([{"container": [{"image": image_ref}]}], {})
	count(denials(resource, [image_ref])) == 1
}

test_gr_011_null_after_requires_delete if {
	base := {"mode": "managed", "type": "azurerm_container_app", "address": "test"}
	every actions in [[], ["create"], ["update"], ["no-op"], ["delete", "create"], ["create", "delete"]] {
		r := object.union(base, {"change": {"actions": actions, "after": null, "after_unknown": true}})
		some msg in deny with input as {"resource_changes": [r]}
		startswith(msg, "GR-011 ")
	}
	every removal in [{"actions": ["delete"], "after": null}, {"actions": ["delete"]}] {
		deleted := object.union(base, {"change": removal})
		found := deny with input as {"resource_changes": [deleted]}
		every msg in found {
			not startswith(msg, "GR-011 ")
		}
	}
}
