package acr.guardrails

import rego.v1

module_path_segment(index, segment) if {
	index % 2 == 0
	segment == "child_modules"
}

module_path_segment(index, segment) if {
	index % 2 == 1
	is_number(segment)
}

module_path(path) if {
	count(path) % 2 == 0
	every index, segment in path {
		module_path_segment(index, segment)
	}
}

registries contains resource if {
	# Only root and child-module paths are modules; values can contain arbitrary objects.
	walk(input.planned_values.root_module, [path, module])
	module_path(path)
	is_object(module)
	resources := object.get(module, "resources", [])
	is_array(resources)
	some resource in resources
	is_object(resource)
	object.get(resource, "mode", "") == "managed"
	object.get(resource, "type", "") == "azurerm_container_registry"
}

registry_values(registry) := values if {
	values := object.get(registry, "values", {})
	is_object(values)
} else := {}

registry_address(registry) := address if {
	address := object.get(registry, "address", "")
	is_string(address)
	address != ""
} else := "<unknown address>"

# Each rule emits its own result, including a successful evaluation. Never infer
# execution of a rule from an empty denial set or a list of expected IDs.
flag_result(registry, id, field, label) := result if {
	failures := {sprintf("%s must be explicitly disabled", [label]) |
		object.get(registry_values(registry), field, null) != false
	}
	result := {"address": registry_address(registry), "id": id, "failures": failures}
}

results contains result if {
	some registry in registries
	result := flag_result(registry, "GR-001", "public_network_access_enabled", "public network access")
}

# Preserve the original deny query for callers that consume findings.
deny contains msg if {
	some result in results
	some failure in result.failures
	msg := sprintf("%s %s: %s", [result.id, result.address, failure])
}

decision := {
	"deny": sort(deny),
	"evaluations": sort([{"address": r.address, "id": r.id, "passed": count(r.failures) == 0} | some r in results]),
}
