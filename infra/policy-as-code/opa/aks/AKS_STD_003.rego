package aks.guardrails

import rego.v1

# Requirement AKS-STD-003: use the Standard or Premium pricing tier for
# production clusters. A plan does not say whether a cluster is production, so
# this denies the Free tier in every plan, as the repository module does.

tier_path := ["body", "sku", "tier"]

deny contains msg if {
	some cluster in clusters
	in_scope(cluster, tier_path)
	not object.get(cluster.change.after, tier_path, null) in {"Standard", "Premium"}
	msg := sprintf("AKS-STD-003 %s: the pricing tier must be Standard or Premium", [cluster.address])
}
