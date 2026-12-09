package loganalytics.guardrails

import rego.v1

# Shared by the Log Analytics test files.
good_tags := {"cost_centre": "shared", "owner": "team", "environment": "test", "data_classification": "internal"}

good_properties := {
	"publicNetworkAccessForQuery": "Disabled",
	"publicNetworkAccessForIngestion": "Disabled",
	"features": {"disableLocalAuth": true, "enableLogAccessUsingOnlyResourcePermissions": false},
}

workspace_after(properties) := {"type": "Microsoft.OperationalInsights/workspaces@2025-07-01", "body": {"properties": properties}, "tags": good_tags}

changed(after, unknown) := {
	"address": "module.law.module.workspace.azapi_resource.this",
	"mode": "managed",
	"type": "azapi_resource",
	"change": {"after": after, "after_unknown": unknown},
}

workspace(properties) := changed(workspace_after(properties), {})

denials(prefix, resources) := {msg |
	some msg in deny with input as {"resource_changes": resources}
	startswith(msg, prefix)
}

# GR-001: public network access for query and for ingestion must each be
# explicitly disabled, and a value the plan cannot show is never a pass.
test_gr_001_public_network_access_must_be_disabled if {
	count(denials("GR-001", [workspace(good_properties)])) == 0
	every properties in [
		object.union(good_properties, {"publicNetworkAccessForQuery": "Enabled"}),
		object.union(good_properties, {"publicNetworkAccessForIngestion": "Enabled"}),
		object.union(good_properties, {"publicNetworkAccessForQuery": "SecuredByPerimeter"}),
		object.remove(good_properties, ["publicNetworkAccessForQuery"]),
		object.remove(good_properties, ["publicNetworkAccessForIngestion"]),
	] {
		count(denials("GR-001", [workspace(properties)])) == 1
	}
	count(denials("GR-001", [workspace({})])) == 2
	every unknown in [
		{"body": true},
		{"body": {"properties": true}},
		{"body": {"properties": {"publicNetworkAccessForQuery": true}}},
		{"body": {"properties": {"publicNetworkAccessForIngestion": true}}},
	] {
		count(denials("GR-001", [changed(workspace_after(good_properties), unknown)])) >= 1
	}
	count(denials("GR-001", [changed({"body": {}}, {"type": true})])) == 1
	count(denials("GR-001", [changed(null, {})])) == 0
	count(denials("GR-001", [changed({"type": "Microsoft.OperationalInsights/workspaces/tables@2025-07-01"}, {})])) == 0
}
