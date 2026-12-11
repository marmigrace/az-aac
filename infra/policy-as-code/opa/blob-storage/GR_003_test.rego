package blobstorage.guardrails

import rego.v1

test_blob_private_endpoint_needs_the_tags if {
	blob := change("azurerm_private_endpoint", {"private_service_connection": [{"subresource_names": ["blob"]}], "tags": {}})
	count(denials("GR-003", [blob])) == 4
}

test_unknown_tags_are_denied if {
	unknown_tags := changed("azurerm_storage_account", good_account, {"tags": true})
	count(denials("GR-003", [unknown_tags])) == 4
}

test_unknown_endpoint_target_is_denied if {
	unknown_target := changed("azurerm_private_endpoint", {"tags": {}}, {"private_service_connection": true})
	count(denials("GR-003", [unknown_target])) == 4
}

test_other_private_endpoints_are_not_checked if {
	other := change("azurerm_private_endpoint", {"private_service_connection": [{"subresource_names": ["file"]}], "tags": {}})
	count(denials("GR-003", [other])) == 0
}

test_blank_tag_on_the_account_is_denied if {
	tags := object.union(good_tags, {"cost_centre": "  "})
	denied := denials("GR-003", [account(object.union(good_account, {"tags": tags}))])
	denied == {"GR-003 module.blob.azurerm_storage_account.this: tag cost_centre must have a non-blank value"}
}
