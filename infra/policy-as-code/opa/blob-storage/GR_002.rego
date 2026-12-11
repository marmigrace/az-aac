package blobstorage.guardrails

import rego.v1

# Guardrail GR-002. Requirements: BLOB-STD-003.

deny contains msg if {
	some account in accounts
	not set_to(account, ["https_traffic_only_enabled"], {true})
	msg := sprintf("GR-002 %s: secure transfer must be explicitly required", [account.address])
}

deny contains msg if {
	some account in accounts
	not set_to(account, ["min_tls_version"], {"TLS1_2", "TLS1_3"})
	msg := sprintf("GR-002 %s: minimum TLS version must be 1.2 or higher", [account.address])
}
