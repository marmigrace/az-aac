package aks.guardrails

import rego.v1

required_tags := {"cost_centre", "owner", "environment", "data_classification"}

nonblank(value) if {
	is_string(value)
	trim_space(value) != ""
}

# Node pools do not inherit cluster tags, so each pool is checked as well.
tag_targets contains [cluster, cluster.address, ["tags"]] if {
	some cluster in clusters
	cluster.type == "azapi_resource"
}

# An azapi update resource carries cluster tags inside its body.
tag_targets contains [cluster, cluster.address, ["body", "tags"]] if {
	some cluster in clusters
	cluster.type == "azapi_update_resource"
	in_scope(cluster, ["body", "tags"])
}

tag_targets contains [pool, pool.address, path] if {
	some pool in pools
	path := ["body", "properties", "tags"]
	in_scope(pool, path)
}

tag_targets contains [cluster, address, path] if {
	some [cluster, index, _] in inline_pools
	path := array.concat(inline_path, [index, "tags"])
	in_scope(cluster, path)
	address := sprintf("%s agentPoolProfiles[%d]", [cluster.address, index])
}

deny contains msg if {
	some [resource, address, path] in tag_targets
	some key in required_tags
	not nonblank(object.get(resource.change.after, array.concat(path, [key]), null))
	msg := sprintf("GR-003 %s: tag %s must have a non-blank value", [address, key])
}

deny contains msg if {
	some resource in azapi
	unknown(resource, ["type"])
	msg := sprintf("GR-003 %s: resource type is unknown and cannot be checked", [resource.address])
}
