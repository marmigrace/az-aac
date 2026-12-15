package acr.guardrails

import rego.v1

results contains result if {
	some registry in registries
	result := flag_result(registry, "ACR-STD-005", "anonymous_pull_enabled", "anonymous pull")
}
