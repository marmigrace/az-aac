package aisearch.guardrails

import rego.v1

# GR-004 SEA-STD-004.
test_gr_004_local_auth if {
	ok := object.union(good, {"local_authentication_enabled": false})
	count(denials([resource(ok, {})])) == 0
	count(denials([resource(ok, {"local_authentication_enabled": true})])) == 1
	count(denials([resource(object.remove(ok, ["local_authentication_enabled"]), {})])) == 1
	every value in [true, null, 0, "false"] {
		bad := object.union(ok, {"local_authentication_enabled": value})
		count(denials([resource(bad, {})])) == 1
	}
	base := resource(good, {})
	missing := object.union(object.remove(base, ["change"]), {"change": {}})
	some msg in denials([missing])
	startswith(msg, "GR-004 ")
	masked := object.union(base, {"change": {"after_unknown": true}})
	some masked_msg in denials([masked])
	startswith(masked_msg, "GR-004 ")
}

test_gr_004_null_after_requires_delete if {
	base := {"mode": "managed", "type": "azurerm_search_service", "address": "test"}
	every actions in [[], ["create"], ["update"], ["no-op"], ["delete", "create"], ["create", "delete"]] {
		r := object.union(base, {"change": {"actions": actions, "after": null, "after_unknown": true}})
		some msg in deny with input as {"resource_changes": [r]}
		startswith(msg, "GR-004 ")
	}
	every removal in [{"actions": ["delete"], "after": null}, {"actions": ["delete"]}] {
		deleted := object.union(base, {"change": removal})
		found := deny with input as {"resource_changes": [deleted]}
		every msg in found {
			not startswith(msg, "GR-004 ")
		}
	}
}
