package eventhubs.guardrails

import rego.v1

# Guardrail GR-002. Requirements: EH-STD-004, EH-STD-005.

deny contains msg if {
	some namespace in namespaces
	not set_to(namespace, ["minimum_tls_version"], {"1.2", "1.3"})
	msg := sprintf("GR-002 %s: minimum TLS version must be 1.2 or higher", [namespace.address])
}

deny contains msg if {
	some namespace in namespaces
	not set_to(namespace, ["local_authentication_enabled"], {false})
	msg := sprintf("GR-002 %s: local (SAS) authentication must be explicitly disabled", [namespace.address])
}

# A shared access rule creates long-lived keys, which Terraform keeps in state.
shared_access_types := {"azurerm_eventhub_namespace_authorization_rule", "azurerm_eventhub_authorization_rule"}

deny contains msg if {
	some type in shared_access_types
	some rule in managed(type)
	msg := sprintf("GR-002 %s: shared access rules are not allowed; use Microsoft Entra ID", [rule.address])
}
