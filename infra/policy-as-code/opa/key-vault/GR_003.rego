package keyvault.guardrails

import rego.v1

# Guardrail GR-003. Requirements: KV-STD-007, KV-REQ-007.

required_tags := {"cost_centre", "owner", "environment", "data_classification"}

taggable contains resource if some resource in vaults

# Key Vault private endpoints, and any whose target cannot be known.
taggable contains endpoint if {
	some endpoint in of_type("microsoft.network/privateendpoints@")
	targets_key_vault(endpoint)
}

targets_key_vault(endpoint) if {
	some connection in endpoint.change.after.body.properties.privateLinkServiceConnections
	some group in connection.properties.groupIds
	lower(group) == "vault"
}

connections := ["body", "properties", "privateLinkServiceConnections"]

targets_key_vault(endpoint) if unknown(endpoint, connections)

targets_key_vault(endpoint) if {
	some connection in endpoint.change.after_unknown.body.properties.privateLinkServiceConnections
	connection.properties.groupIds == true
}

targets_key_vault(endpoint) if {
	some connection in endpoint.change.after_unknown.body.properties.privateLinkServiceConnections
	some flag in connection.properties.groupIds
	flag == true
}

nonblank(resource, key) if {
	not unknown(resource, ["tags", key])
	value := object.get(resource.change.after, ["tags", key], null)
	is_string(value)
	trim_space(value) != ""
}

deny contains msg if {
	some resource in taggable
	some key in required_tags
	not nonblank(resource, key)
	msg := sprintf("GR-003 %s: tag %s must have a non-blank value", [resource.address, key])
}
