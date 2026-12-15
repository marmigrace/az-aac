package eventhubs.guardrails

import rego.v1

# Requirement EH-STD-009.

lock(after, unknown) := {
	"address": "module.eh.azurerm_management_lock.this[0]",
	"module_address": "module.eh",
	"mode": "managed",
	"type": "azurerm_management_lock",
	"change": {"after": after, "after_unknown": unknown},
}

ns(after) := object.union(namespace(after), {"module_address": "module.eh"})

test_eh_std_009_lock_with_unknown_scope_in_same_module_is_denied if {
	plan := [ns(good_namespace), lock({"lock_level": "CanNotDelete"}, {"scope": true})]
	count(denials("EH-STD-009", plan)) == 1
}

test_eh_std_009_lock_with_known_scope_passes if {
	id := "/subscriptions/s/resourceGroups/r/providers/Microsoft.EventHub/namespaces/n"
	plan := [ns(object.union(good_namespace, {"id": id})), lock({"lock_level": "CanNotDelete", "scope": id}, {})]
	count(denials("EH-STD-009", plan)) == 0
}

test_eh_std_009_no_lock_is_denied if {
	count(denials("EH-STD-009", [ns(good_namespace)])) == 1
}

test_eh_std_009_read_only_lock_is_denied if {
	plan := [ns(good_namespace), lock({"lock_level": "ReadOnly"}, {"scope": true})]
	count(denials("EH-STD-009", plan)) == 1
}

test_eh_std_009_unknown_lock_level_is_denied if {
	plan := [ns(good_namespace), lock({"lock_level": "CanNotDelete"}, {"scope": true, "lock_level": true})]
	count(denials("EH-STD-009", plan)) == 1
}

test_eh_std_009_lock_in_another_module_is_denied if {
	other := object.union(lock({"lock_level": "CanNotDelete"}, {"scope": true}), {"module_address": "module.other"})
	count(denials("EH-STD-009", [ns(good_namespace), other])) == 1
}

test_eh_std_009_lock_on_another_known_scope_is_denied if {
	id := "/subscriptions/s/resourceGroups/r/providers/Microsoft.EventHub/namespaces/n"
	plan := [ns(object.union(good_namespace, {"id": id})), lock({"lock_level": "CanNotDelete", "scope": "/subscriptions/s/other"}, {})]
	count(denials("EH-STD-009", plan)) == 1
}

test_eh_std_009_lock_being_deleted_does_not_count if {
	plan := [ns(good_namespace), lock(null, {})]
	count(denials("EH-STD-009", plan)) == 1
}

test_eh_std_009_each_namespace_needs_its_own_lock if {
	first := ns(object.union(good_namespace, {"id": "/one"}))
	second := object.union(first, {"address": "module.eh.azurerm_eventhub_namespace.other", "change": {"after": {"id": "/two"}, "after_unknown": {}}})
	unknown := lock({"lock_level": "CanNotDelete"}, {"scope": true})
	count(denials("EH-STD-009", [first, second, unknown])) == 2
	known := lock({"lock_level": "CanNotDelete", "scope": "/one"}, {})
	count(denials("EH-STD-009", [first, second, known])) == 1
}

test_eh_std_009_blank_and_unknown_ids_are_denied if {
	every id in ["", " ", null] {
		plan := [ns(object.union(good_namespace, {"id": id})), lock({"lock_level": "CanNotDelete", "scope": id}, {})]
		count(denials("EH-STD-009", plan)) == 1
	}
	target := changed("azurerm_eventhub_namespace", {"id": "/one"}, {"id": true})
	count(denials("EH-STD-009", [target, lock({"lock_level": "CanNotDelete", "scope": "/one"}, {})])) == 1
}

# A create plan: both IDs are unknown, so only the configuration can bind them.
create_ns := {
	"address": "module.a.module.b.azurerm_eventhub_namespace.this[0]",
	"module_address": "module.a.module.b",
	"mode": "managed",
	"type": "azurerm_eventhub_namespace",
	"change": {"after": good_namespace, "after_unknown": {"id": true}},
}

create_lock := {
	"address": "module.a.module.b.azurerm_management_lock.this[0]",
	"module_address": "module.a.module.b",
	"mode": "managed",
	"type": "azurerm_management_lock",
	"change": {"after": {"lock_level": "CanNotDelete"}, "after_unknown": {"scope": true}},
}

create_plan(references) := {
	"resource_changes": [create_ns, create_lock],
	"configuration": {"root_module": {"module_calls": {"a": call({"module_calls": {"b": call({"resources": [{
		"address": "azurerm_management_lock.this",
		"expressions": {"scope": {"references": references}},
	}]})}})}}},
}

call(module) := {"module": module}

own_references := [
	"azurerm_eventhub_namespace.this[0].id",
	"azurerm_eventhub_namespace.this[0]",
	"azurerm_eventhub_namespace.this",
]

eh_009(plan) := [msg | some msg in deny with input as plan; startswith(msg, "EH-STD-009")]

test_eh_std_009_create_plan_lock_on_own_namespace_passes if {
	count(eh_009(create_plan(own_references))) == 0
}

test_eh_std_009_create_plan_lock_on_something_else_is_denied if {
	every references in [
		[],
		["var.scope"],
		["azurerm_eventhub_namespace.other.id", "azurerm_eventhub_namespace.other"],
		["azurerm_eventhub_namespace.this[1].id", "azurerm_eventhub_namespace.this[1]", "azurerm_eventhub_namespace.this"],
		array.concat(own_references, ["var.scope"]),
		["azurerm_eventhub_namespace.this[0].name", "azurerm_eventhub_namespace.this[0]", "azurerm_eventhub_namespace.this"],
	] {
		count(eh_009(create_plan(references))) == 1
	}
}

test_eh_std_009_create_plan_read_only_lock_is_denied if {
	read_only := object.union(create_lock, {"change": {"after": {"lock_level": "ReadOnly"}, "after_unknown": {"scope": true}}})
	plan := object.union(create_plan(own_references), {"resource_changes": [create_ns, read_only]})
	count(eh_009(plan)) == 1
}

test_eh_std_009_create_plan_without_configuration_is_denied if {
	plan := object.remove(create_plan(own_references), ["configuration"])
	count(eh_009(plan)) == 1
}

test_eh_std_009_create_plan_lock_in_other_module_is_denied if {
	other := object.union(create_lock, {"module_address": "module.a", "address": "module.a.azurerm_management_lock.this[0]"})
	plan := object.union(create_plan(own_references), {"resource_changes": [create_ns, other]})
	count(eh_009(plan)) == 1
}

test_eh_std_009_create_plan_indexed_and_non_ascii_modules if {
	ns := object.union(create_ns, {"address": "module.é[0].azurerm_eventhub_namespace.this[0]", "module_address": "module.é[0]"})
	lock := object.union(create_lock, {"address": "module.é[0].azurerm_management_lock.this[0]", "module_address": "module.é[0]"})
	plan := {
		"resource_changes": [ns, lock],
		"configuration": {"root_module": {"module_calls": {"é": call({"resources": [{
			"address": "azurerm_management_lock.this",
			"expressions": {"scope": {"references": own_references}},
		}]})}}},
	}
	count(eh_009(plan)) == 0
}

test_eh_std_009_create_plan_second_unlocked_namespace_is_denied if {
	ns2 := object.union(create_ns, {"address": "module.a.module.b.azurerm_eventhub_namespace.second[0]"})
	plan := object.union(create_plan(own_references), {"resource_changes": [create_ns, ns2, create_lock]})
	count(eh_009(plan)) == 1
}
