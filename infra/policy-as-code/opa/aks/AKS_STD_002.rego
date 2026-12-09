package aks.guardrails

import rego.v1

# Requirement AKS-STD-002: authorise users with Microsoft Entra ID and Azure
# role-based access control, and disable local accounts. This is a
# requirement-level control, not a guardrail.

entra_paths := [
	["body", "properties", "aadProfile", "managed"],
	["body", "properties", "aadProfile", "enableAzureRBAC"],
	["body", "properties", "disableLocalAccounts"],
]

deny contains msg if {
	some cluster in clusters
	some path in entra_paths
	in_scope(cluster, path)
	object.get(cluster.change.after, path, null) != true
	msg := sprintf("AKS-STD-002 %s: %s must be true", [cluster.address, concat(".", path)])
}
