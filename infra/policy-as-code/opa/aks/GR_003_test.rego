package aks.guardrails

import rego.v1

test_cluster_tags if {
	every value in [object.remove(good_tags, {"owner"}), object.union(good_tags, {"owner": " "}), null] {
		count(denials("GR-003", [patched(cluster, "/change/after/tags", value)])) >= 1
	}
}

test_node_pools_do_not_inherit_cluster_tags if {
	count(denials("GR-003", [patched(pool, "/change/after/body/properties/tags", null)])) == 4
	inline := "/change/after/body/properties/agentPoolProfiles/0/tags"
	count(denials("GR-003", [patched(cluster, inline, null)])) == 4
}

test_updates_that_set_tags_must_keep_required_tags if {
	every resource in [
		update(pool_type, {"properties": {"tags": {"owner": "team"}}}),
		update(cluster_type, {"tags": {"owner": "team"}}),
		changed("azapi_update_resource", {"type": pool_type}, {"body": {"properties": {"tags": true}}}),
	] {
		count(denials("GR-003", [resource])) >= 3
	}
	count(denials("GR-003", [update(pool_type, {"properties": {"enableNodePublicIP": false}})])) == 0
}

test_unknown_tags_or_type_fail_closed if {
	hidden := changed("azapi_resource", {"type": cluster_type}, {"tags": true})
	count(denials("GR-003", [hidden])) == 4
	count(denials("GR-003", [changed("azapi_resource", {}, {"type": true})])) == 1
}
