package loganalytics.guardrails

import rego.v1

test_gr_003_blank_tag_is_denied if {
	every value in ["", " \t", null] {
		tags := object.union(good_tags, {"owner": value})
		after := json.patch(workspace_after(good_properties), [{"op": "replace", "path": "/tags", "value": tags}])
		count(denials("GR-003", [changed(after, {})])) == 1
	}
}

test_gr_003_unknown_tags_are_denied if {
	count(denials("GR-003", [changed(workspace_after(good_properties), {"tags": true})])) == 4
}

test_gr_003_one_unknown_tag_is_denied if {
	count(denials("GR-003", [changed(workspace_after(good_properties), {"tags": {"owner": true}})])) == 1
}

test_gr_003_good_tags_pass if {
	count(denials("GR-003", [workspace(good_properties)])) == 0
}

test_gr_003_table_tags_are_not_checked if {
	count(denials("GR-003", [changed({"type": "Microsoft.OperationalInsights/workspaces/tables@2025-07-01", "tags": {}}, {})])) == 0
}

# GR-003: the workspace carries the four tags, non-blank.
test_gr_003_missing_tag_is_denied if {
	after := json.patch(workspace_after(good_properties), [{"op": "replace", "path": "/tags", "value": object.remove(good_tags, ["owner"])}])
	count(denials("GR-003", [changed(after, {})])) == 1
}
