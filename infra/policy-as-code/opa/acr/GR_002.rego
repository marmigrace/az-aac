package acr.guardrails

import rego.v1

deny contains msg if {
	some registry in registries
	object.get(registry_values(registry), "admin_enabled", null) != false
	msg := sprintf("GR-002 %s: local admin account must be explicitly disabled", [registry_address(registry)])
}
