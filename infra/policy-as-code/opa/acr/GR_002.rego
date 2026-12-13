package acr.guardrails

import rego.v1

# Historical identity check kept alongside ACR-STD-004. No TLS or encryption evidence.
results contains result if {
	some registry in registries
	result := flag_result(registry, "GR-002", "admin_enabled", "local admin account")
}
