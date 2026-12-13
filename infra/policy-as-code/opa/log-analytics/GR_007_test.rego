package loganalytics.guardrails

import rego.v1

test_gr_007_retention_range if {
	every n in [30, 90, 730] {
		count(denials("GR-007", [workspace({"retentionInDays": n})])) == 0
	}
	every n in [29, 731, 30.5, "90", null, false] {
		count(denials("GR-007", [workspace({"retentionInDays": n})])) == 1
	}
	count(denials("GR-007", [workspace({})])) == 1
}

test_gr_007_scope_and_unknowns if {
	after := workspace_after({"retentionInDays": 30})
	every unknown in [true, {"type": true}, {"body": true}, {"body": {"properties": true}}, {"body": {"properties": {"retentionInDays": true}}}] {
		count(denials("GR-007", [changed(after, unknown)])) == 1
	}
	count(denials("GR-007", [changed(object.remove(after, ["type"]), {})])) == 1
	count(denials("GR-007", [changed(object.union(after, {"type": "Microsoft.OperationalInsights/workspaces@"}), {})])) == 1
	count(denials("GR-007", [changed({"type": "Microsoft.OperationalInsights/workspaces/tables@2025-07-01"}, {})])) == 0
}

test_gr_007_null_after_requires_delete if {
	base := {"mode": "managed", "type": "azapi_resource", "address": "test"}
	every actions in [[], ["create"], ["update"], ["no-op"], ["delete", "create"], ["create", "delete"]] {
		r := object.union(base, {"change": {"actions": actions, "after": null, "after_unknown": true}})
		some msg in deny with input as {"resource_changes": [r]}
		startswith(msg, "GR-007 ")
	}
	every removal in [{"actions": ["delete"], "after": null}, {"actions": ["delete"]}] {
		deleted := object.union(base, {"change": removal})
		found := deny with input as {"resource_changes": [deleted]}
		every msg in found {
			not startswith(msg, "GR-007 ")
		}
	}
}
