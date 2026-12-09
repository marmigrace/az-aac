package keyvault.guardrails

import rego.v1

endpoint(groups, tags, unknown) := object.union(
	changed({"type": "Microsoft.Network/privateEndpoints@2025-05-01", "tags": tags, "body": {"properties": {"privateLinkServiceConnections": [{"properties": {"groupIds": groups}}]}}}, unknown),
	{"address": "module.kv.module.vault.azapi_resource.private_endpoints[\"vault\"]"},
)

# GR-003: the vault and its private endpoint carry the four tags, non-blank.
test_gr_003_vault_and_its_private_endpoint_need_tags if {
	every tags in [
		object.remove(good_tags, ["owner"]),
		object.union(good_tags, {"owner": ""}),
		object.union(good_tags, {"owner": " \t"}),
		object.union(good_tags, {"owner": null}),
	] {
		after := json.patch(vault_after(good_properties), [{"op": "replace", "path": "/tags", "value": tags}])
		count(denials("GR-003", [changed(after, {})])) == 1
		count(denials("GR-003", [endpoint(["vault"], tags, {})])) == 1
	}
	count(denials("GR-003", [vault(good_properties), endpoint(["vault"], good_tags, {})])) == 0
	count(denials("GR-003", [changed(vault_after(good_properties), {"tags": true})])) == 4
	count(denials("GR-003", [changed(vault_after(good_properties), {"tags": {"owner": true}})])) == 1

	# Another service's endpoint is not this control's business.
	count(denials("GR-003", [endpoint(["registry"], {}, {})])) == 0

	# A target the plan cannot show could be a vault.
	every unknown in [
		{"body": true},
		{"body": {"properties": {"privateLinkServiceConnections": true}}},
		{"body": {"properties": {"privateLinkServiceConnections": [{"properties": {"groupIds": true}}]}}},
		{"body": {"properties": {"privateLinkServiceConnections": [{"properties": {"groupIds": [true]}}]}}},
	] {
		count(denials("GR-003", [endpoint([], {}, unknown)])) == 4
	}
}
