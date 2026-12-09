package aks.guardrails

import rego.v1

# Requirement AKS-STD-004: separate system and user node pools across
# availability zones, with at least three system nodes and two user nodes.
# This is a requirement-level control, not a guardrail. The standard excepts a
# region without zones and AKS Automatic; no exception route is built here.

minimum_nodes := {"System": 3, "User": 2}

# The fewest nodes a pool can have: minCount with the autoscaler, else count.
fewest(pool) := object.get(pool, "minCount", null) if object.get(pool, "enableAutoScaling", false) == true

fewest(pool) := object.get(pool, "count", null) if object.get(pool, "enableAutoScaling", false) != true

meets(pool, mode) if {
	pool.mode == mode
	nodes := fewest(pool)
	is_number(nodes)
	nodes >= minimum_nodes[mode]
	zones := object.get(pool, "availabilityZones", null)
	is_array(zones)
	count(zones) >= 2
}

# Pool resources, and updates of a pool that set its mode.
pool_bodies contains [resource, properties] if {
	some resource in pools
	properties := object.get(resource.change.after, ["body", "properties"], {})
}

deny contains msg if {
	some cluster in clusters
	cluster.type == "azapi_resource"
	not system_pool_in(cluster)
	msg := sprintf("AKS-STD-004 %s: needs a system pool of at least 3 nodes across zones", [cluster.address])
}

system_pool_in(cluster) if {
	some profile in object.get(cluster.change.after, inline_path, [])
	meets(profile, "System")
}

# Pool resources name their cluster by an ID that is unknown in a first plan, so
# a user pool anywhere in the plan counts.
user_pool_planned if {
	some [_, properties] in pool_bodies
	meets(properties, "User")
}

user_pool_planned if {
	some [_, _, profile] in inline_pools
	meets(profile, "User")
}

deny contains msg if {
	some cluster in clusters
	cluster.type == "azapi_resource"
	not user_pool_planned
	msg := sprintf("AKS-STD-004 %s: needs a user pool of at least 2 nodes across zones", [cluster.address])
}

# A pool that says its mode must keep that mode's minimum.
deny contains msg if {
	some [resource, properties] in pool_bodies
	mode := properties.mode
	minimum_nodes[mode]
	not meets(properties, mode)
	msg := sprintf("AKS-STD-004 %s: %s pool is below its minimum nodes or zones", [resource.address, mode])
}

# A full pool resource must say it is a system or user pool.
deny contains msg if {
	some [resource, properties] in pool_bodies
	resource.type == "azapi_resource"
	not object.get(properties, "mode", null) in {"System", "User"}
	msg := sprintf("AKS-STD-004 %s: node pool mode must be System or User", [resource.address])
}
