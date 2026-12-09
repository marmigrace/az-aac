package aks.guardrails

import rego.v1

test_aks_std_005_cluster_upgrade_channel_must_be_on if {
	off := patched(cluster, "/change/after/body/properties/autoUpgradeProfile/upgradeChannel", "none")
	count(denials("AKS-STD-005", [off])) == 1
}

# The node-image cluster channel does not upgrade the Kubernetes version.
test_aks_std_005_node_image_is_not_a_version_upgrade_channel if {
	nodes := patched(cluster, "/change/after/body/properties/autoUpgradeProfile/upgradeChannel", "node-image")
	count(denials("AKS-STD-005", [nodes])) == 1
}

test_aks_std_005_node_os_upgrade_channel_must_be_on if {
	off := patched(cluster, "/change/after/body/properties/autoUpgradeProfile/nodeOSUpgradeChannel", "None")
	count(denials("AKS-STD-005", [off])) == 1
	count(denials("AKS-STD-005", [cluster])) == 0
}
