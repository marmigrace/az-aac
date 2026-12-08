package aks.guardrails

import rego.v1

# The Azure Verified Module creates azapi resources. resource_changes is used
# because after_unknown is needed to fail closed. Deletions have a null "after".
azapi contains resource if {
	some resource in input.resource_changes
	resource.mode == "managed"
	resource.type in {"azapi_resource", "azapi_update_resource"}
	is_object(resource.change.after)
}

# The ARM type without its API version, so child types never match the parent.
arm_type(resource) := lower(split(resource.change.after.type, "@")[0]) if is_string(resource.change.after.type)

clusters contains resource if {
	some resource in azapi
	arm_type(resource) == "microsoft.containerservice/managedclusters"
}

pools contains resource if {
	some resource in azapi
	arm_type(resource) == "microsoft.containerservice/managedclusters/agentpools"
}

# True when the value at path, or anything containing it, is unknown.
unknown(resource, path) if {
	some length in numbers.range(1, count(path))
	object.get(resource.change.after_unknown, array.slice(path, 0, length), false) == true
}

# A full resource must set the value. An update only changes what it sets, so it
# is checked when the value is present or cannot be known.
in_scope(resource, _) if resource.type == "azapi_resource"

in_scope(resource, path) if {
	resource.type == "azapi_update_resource"
	object.get(resource.change.after, path, "<absent>") != "<absent>"
}

in_scope(resource, path) if {
	resource.type == "azapi_update_resource"
	unknown(resource, path)
}

private_path := ["body", "properties", "apiServerAccessProfile", "enablePrivateCluster"]

public_ip_path := ["body", "properties", "enableNodePublicIP"]

inline_path := ["body", "properties", "agentPoolProfiles"]

# Pools declared inline in a cluster body.
inline_pools contains [cluster, index, profile] if {
	some cluster in clusters
	some index, profile in object.get(cluster.change.after, inline_path, [])
}

# A type that is not known could be a cluster or node pool.
deny contains msg if {
	some resource in azapi
	unknown(resource, ["type"])
	msg := sprintf("GR-001 %s: resource type is unknown and cannot be checked", [resource.address])
}

deny contains msg if {
	some cluster in clusters
	in_scope(cluster, private_path)
	object.get(cluster.change.after, private_path, null) != true
	msg := sprintf("GR-001 %s: cluster must be private", [cluster.address])
}

deny contains msg if {
	some pool in pools
	in_scope(pool, public_ip_path)
	object.get(pool.change.after, public_ip_path, null) != false
	msg := sprintf("GR-001 %s: node public IP must be disabled", [pool.address])
}

deny contains msg if {
	some [cluster, index, profile] in inline_pools
	path := array.concat(inline_path, [index, "enableNodePublicIP"])
	in_scope(cluster, path)
	object.get(profile, "enableNodePublicIP", null) != false
	msg := sprintf("GR-001 %s agentPoolProfiles[%d]: node public IP must be disabled", [cluster.address, index])
}

deny contains msg if {
	some cluster in clusters
	unknown(cluster, inline_path)
	msg := sprintf("GR-001 %s: inline node pools are unknown and cannot be checked", [cluster.address])
}

# An unknown or null entry would make the value lookups above undefined.
deny contains msg if {
	some [cluster, index, profile] in inline_pools
	not is_object(profile)
	msg := sprintf("GR-001 %s agentPoolProfiles[%d]: node pool is unknown and cannot be checked", [cluster.address, index])
}
