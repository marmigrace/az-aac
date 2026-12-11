package blobstorage.guardrails

import rego.v1

good_tags := {"cost_centre": "shared", "owner": "team", "environment": "test", "data_classification": "internal"}

good_account := {
	"public_network_access_enabled": false,
	"min_tls_version": "TLS1_2",
	"https_traffic_only_enabled": true,
	"tags": good_tags,
}

change(type, after) := changed(type, after, {})

changed(type, after, unknown) := {
	"address": sprintf("module.blob.%s.this", [type]),
	"mode": "managed",
	"type": type,
	"change": {"after": after, "after_unknown": unknown},
}

account(after) := change("azurerm_storage_account", after)

denials(guardrail, resources) := {msg |
	some msg in deny with input as {"resource_changes": resources}
	startswith(msg, guardrail)
}

public_denial := "GR-001 module.blob.azurerm_storage_account.this: public network access must be explicitly disabled"

test_compliant_account_passes if {
	count(denials("GR-001", [account(good_account)])) == 0
}

test_public_access_must_be_explicitly_disabled if {
	every after in [
		object.union(good_account, {"public_network_access_enabled": true}),
		object.union(good_account, {"public_network_access_enabled": "false"}),
		object.remove(good_account, ["public_network_access_enabled"]),
	] {
		denials("GR-001", [account(after)]) == {public_denial}
	}
}

test_unknown_public_access_is_denied if {
	# The value is left in "after" so that only after_unknown can cause the denial.
	unknown := {"public_network_access_enabled": true}
	denials("GR-001", [changed("azurerm_storage_account", good_account, unknown)]) == {public_denial}
}

test_deleted_and_data_resources_are_ignored if {
	deleted := account(null)
	data_source := object.union(account({}), {"mode": "data"})
	count(denials("GR-001", [deleted, data_source])) == 0
}
