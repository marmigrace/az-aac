package blobstorage.guardrails

import rego.v1

tls_denial := "GR-002 module.blob.azurerm_storage_account.this: minimum TLS version must be 1.2 or higher"

https_denial := "GR-002 module.blob.azurerm_storage_account.this: secure transfer must be explicitly required"

test_secure_transfer_must_be_explicitly_required if {
	every after in [
		object.union(good_account, {"https_traffic_only_enabled": false}),
		object.union(good_account, {"https_traffic_only_enabled": "true"}),
		object.remove(good_account, ["https_traffic_only_enabled"]),
	] {
		denials("GR-002", [account(after)]) == {https_denial}
	}
	unknown := {"https_traffic_only_enabled": true}
	denials("GR-002", [changed("azurerm_storage_account", good_account, unknown)]) == {https_denial}
}

test_minimum_tls_must_be_1_2_or_higher if {
	every version in ["TLS1_0", "TLS1_1", "1.2", null] {
		denials("GR-002", [account(object.union(good_account, {"min_tls_version": version}))]) == {tls_denial}
	}
	denials("GR-002", [account(object.remove(good_account, ["min_tls_version"]))]) == {tls_denial}
	every version in ["TLS1_2", "TLS1_3"] {
		count(denials("GR-002", [account(object.union(good_account, {"min_tls_version": version}))])) == 0
	}
}
