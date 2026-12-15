package keyvault.guardrails

import rego.v1

delete_only(change) if {
	change.actions == ["delete"]
	object.get(change, "after", null) == null
}

# Shared with GR-006. An untyped resource could be a vault.
identity_azapi_resources := {resource |
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type == "azapi_resource"
	not delete_only(resource.change)
}

known_arm_type(resource) if {
	mask := object.get(resource.change, "after_unknown", {})
	is_object(mask)
	object.get(mask, "type", false) == false
	regex.match(`^[A-Za-z0-9.]+(?:/[A-Za-z0-9.-]+)+@[^/ $@{}]+$`, resource.change.after.type)
}

# GR-005 KV-STD-004.
# The requirement rule checks this same property. Count one setting.
deny contains msg if {
	some resource in vaults
	known_arm_type(resource)
	not set_to(resource, ["body", "properties", "enableRbacAuthorization"], {true})
	msg := sprintf("GR-005 %s: Require the Key Vault data plane to use Azure role-based access control.", [object.get(resource, "address", "unknown")])
}

deny contains msg if {
	some resource in identity_azapi_resources
	not known_arm_type(resource)
	msg := sprintf("GR-005 %s: cannot confirm AzAPI type", [object.get(resource, "address", "unknown")])
}
