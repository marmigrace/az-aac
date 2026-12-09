package aks.guardrails

import rego.v1

test_aks_std_003_tier_must_not_be_free if {
	every tier in ["Standard", "Premium"] {
		count(denials("AKS-STD-003", [patched(cluster, "/change/after/body/sku/tier", tier)])) == 0
	}
	every tier in ["Free", null] {
		count(denials("AKS-STD-003", [patched(cluster, "/change/after/body/sku/tier", tier)])) == 1
	}
	count(denials("AKS-STD-003", [update(cluster_type, {"sku": {"tier": "Free"}})])) == 1
}
