package aks.guardrails

import rego.v1

test_aks_std_004_a_user_pool_is_required if {
	count(denials("AKS-STD-004", [cluster])) == 1
}

test_aks_std_004_pools_keep_their_minimum_nodes_and_zones if {
	count(denials("AKS-STD-004", [cluster, pool])) == 0
	every field, value in {"minCount": 2, "availabilityZones": []} {
		path := sprintf("/change/after/body/properties/agentPoolProfiles/0/%s", [field])
		count(denials("AKS-STD-004", [patched(cluster, path, value), pool])) == 1
	}

	# One message for the cluster and one for the pool.
	small := patched(pool, "/change/after/body/properties/minCount", 1)
	count(denials("AKS-STD-004", [cluster, small])) == 2
}

test_aks_std_004_one_zone_is_not_across_zones if {
	system := patched(cluster, "/change/after/body/properties/agentPoolProfiles/0/availabilityZones", ["1"])
	count(denials("AKS-STD-004", [system, pool])) == 1
	user := patched(pool, "/change/after/body/properties/availabilityZones", ["1"])
	count(denials("AKS-STD-004", [cluster, user])) == 2
}

# With the autoscaler off, count is what the pool has, whatever minCount says.
test_aks_std_004_without_the_autoscaler_the_count_is_checked if {
	fixed := patched(pool, "/change/after/body/properties/enableAutoScaling", false)
	enough := patched(fixed, "/change/after/body/properties/count", 2)
	count(denials("AKS-STD-004", [cluster, enough])) == 0
	short := patched(fixed, "/change/after/body/properties/count", 1)
	count(denials("AKS-STD-004", [cluster, short])) == 2
	count(denials("AKS-STD-004", [cluster, fixed])) == 2
}

test_aks_std_004_a_pool_mode_must_be_system_or_user if {
	every mode in ["Gateway", "user", null] {
		# One for the missing user pool and one for the mode itself.
		bad := patched(pool, "/change/after/body/properties/mode", mode)
		count(denials("AKS-STD-004", [cluster, bad])) == 2
	}
}
