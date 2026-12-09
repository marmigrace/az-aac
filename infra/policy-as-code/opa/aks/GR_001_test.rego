package aks.guardrails

import rego.v1

cluster_type := "Microsoft.ContainerService/managedClusters@2026-03-01"

pool_type := "Microsoft.ContainerService/managedClusters/agentPools@2026-01-02-preview"

good_tags := {"cost_centre": "shared", "owner": "team", "environment": "test", "data_classification": "internal"}

changed(type, after, unknown) := {
	"address": "module.aks.azapi_resource.this",
	"mode": "managed",
	"type": type,
	"change": {"after": after, "after_unknown": unknown},
}

zones := ["1", "2", "3"]

good_inline := {
	"name": "system", "mode": "System", "enableAutoScaling": true, "minCount": 3,
	"availabilityZones": zones, "enableNodePublicIP": false, "tags": good_tags,
}

cluster_after := {"type": cluster_type, "tags": good_tags, "body": {
	"sku": {"name": "Base", "tier": "Standard"},
	"properties": {
		"aadProfile": {"managed": true, "enableAzureRBAC": true},
		"disableLocalAccounts": true,
		"autoUpgradeProfile": {"upgradeChannel": "stable", "nodeOSUpgradeChannel": "NodeImage"},
		"apiServerAccessProfile": {"enablePrivateCluster": true},
		"agentPoolProfiles": [good_inline],
	},
}}

pool_after := {"type": pool_type, "body": {"properties": {
	"mode": "User", "enableAutoScaling": true, "minCount": 2,
	"availabilityZones": zones, "enableNodePublicIP": false, "tags": good_tags,
}}}

cluster := changed("azapi_resource", cluster_after, {})

pool := changed("azapi_resource", pool_after, {})

update(type, body) := changed("azapi_update_resource", {"type": type, "body": body}, {})

patched(resource, path, value) := json.patch(resource, [{"op": "add", "path": path, "value": value}])

denials(guardrail, resources) := {msg |
	some msg in deny with input as {"resource_changes": resources}
	startswith(msg, guardrail)
}

test_compliant_plan_passes if {
	result := deny with input as {"resource_changes": [cluster, pool]}
	count(result) == 0
}

test_private_cluster_is_required if {
	path := "/change/after/body/properties/apiServerAccessProfile"
	every value in [{"enablePrivateCluster": false}, {}, null] {
		count(denials("GR-001", [patched(cluster, path, value)])) == 1
	}
}

test_node_public_ip_must_be_false if {
	every value in [true, null] {
		count(denials("GR-001", [patched(pool, "/change/after/body/properties/enableNodePublicIP", value)])) == 1
		inline := "/change/after/body/properties/agentPoolProfiles/0/enableNodePublicIP"
		count(denials("GR-001", [patched(cluster, inline, value)])) == 1
	}
}

test_type_match_ignores_case if {
	lowered := patched(pool, "/change/after/type", lower(pool_type))
	count(denials("GR-001", [patched(lowered, "/change/after/body/properties/enableNodePublicIP", true)])) == 1
}

test_unknown_body_or_type_fails_closed if {
	every unknown in [
		{"body": true},
		{"body": {"properties": true}},
		{"body": {"properties": {"agentPoolProfiles": true}}},
	] {
		count(denials("GR-001", [changed("azapi_resource", {"type": cluster_type}, unknown)])) >= 1
	}
	count(denials("GR-001", [changed("azapi_resource", {}, {"type": true})])) == 1
}

test_updates_cannot_weaken if {
	every resource in [
		update(cluster_type, {"properties": {"apiServerAccessProfile": {"enablePrivateCluster": false}}}),
		update(cluster_type, {"properties": {"agentPoolProfiles": [{"enableNodePublicIP": true}]}}),
		update(pool_type, {"properties": {"enableNodePublicIP": true}}),
		changed("azapi_update_resource", {"type": pool_type}, {"body": true}),
		changed("azapi_update_resource", {"type": pool_type}, {"body": {"properties": {"enableNodePublicIP": true}}}),
	] {
		count(denials("GR-001", [resource])) >= 1
	}
}

test_partial_updates_pass if {
	count(denials("GR-001", [update(cluster_type, {"properties": {"kubernetesVersion": "1.0"}})])) == 0
}

test_other_azapi_types_and_deletes_are_ignored if {
	other := changed("azapi_resource", {"type": "Microsoft.Authorization/locks@2020-05-01"}, {})
	deleted := changed("azapi_resource", null, {})
	count(denials("GR-001", [other, deleted])) == 0
}

test_unknown_inline_pool_element_denied if {
	every type in ["azapi_resource", "azapi_update_resource"] {
		hidden := changed(
			type,
			{"type": cluster_type, "tags": good_tags, "body": {"properties": {
				"apiServerAccessProfile": {"enablePrivateCluster": true},
				"agentPoolProfiles": [good_inline, null],
			}}},
			{"body": {"properties": {"agentPoolProfiles": [{}, true]}}},
		)
		count(denials("GR-001", [hidden])) == 1
		count(denials("GR-003", [hidden])) >= 1
	}
}
