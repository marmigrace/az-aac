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

deny contains msg if {
	some registry in registries
	object.get(registry_values(registry), "public_network_access_enabled", null) != false
	msg := sprintf("GR-001 %s: public network access must be explicitly disabled", [registry_address(registry)])
}
