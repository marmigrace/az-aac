package aks.guardrails

import rego.v1

# Requirement AKS-STD-005: turn on automatic upgrades for both the Kubernetes
# version and the node operating system. The node-image cluster channel does not
# upgrade the Kubernetes version, so it is not accepted for the first. This is a
# requirement-level control, not a guardrail.

upgrade_channels := {
	"upgradeChannel": {"patch", "stable", "rapid"},
	"nodeOSUpgradeChannel": {"NodeImage", "SecurityPatch", "Unmanaged"},
}

deny contains msg if {
	some cluster in clusters
	some name, allowed in upgrade_channels
	path := ["body", "properties", "autoUpgradeProfile", name]
	in_scope(cluster, path)
	not object.get(cluster.change.after, path, null) in allowed
	msg := sprintf("AKS-STD-005 %s: %s must be one of %s", [cluster.address, name, concat(", ", sort(allowed))])
}
