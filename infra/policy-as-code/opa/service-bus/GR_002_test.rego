package servicebus.guardrails

import rego.v1

test_tls_must_be_1_2_or_higher if {
	every after in [
		object.union(good_namespace, {"minimum_tls_version": "1.0"}),
		object.union(good_namespace, {"minimum_tls_version": "1.1"}),
		object.remove(good_namespace, ["minimum_tls_version"]),
	] {
		count(denials("GR-002", [namespace(after)])) == 1
	}
	count(denials("GR-002", [namespace(object.union(good_namespace, {"minimum_tls_version": "1.3"}))])) == 0
}

test_local_authentication_must_be_disabled if {
	every after in [
		object.union(good_namespace, {"local_auth_enabled": true}),
		object.remove(good_namespace, ["local_auth_enabled"]),
	] {
		count(denials("GR-002", [namespace(after)])) == 1
	}
}

test_unknown_tls_and_local_authentication_are_denied if {
	every unknown in [{"minimum_tls_version": true}, {"local_auth_enabled": true}] {
		count(denials("GR-002", [changed("azurerm_servicebus_namespace", good_namespace, unknown)])) == 1
	}
}

test_any_shared_access_rule_is_denied if {
	every type in ["azurerm_servicebus_namespace_authorization_rule", "azurerm_servicebus_queue_authorization_rule", "azurerm_servicebus_topic_authorization_rule"] {
		# Even with no namespace in the plan: the rule creates keys that are kept in state.
		count(denials("GR-002", [change(type, {"name": "send", "send": true})])) == 1
	}
}

test_deleted_shared_access_rule_is_ignored if {
	count(denials("GR-002", [change("azurerm_servicebus_queue_authorization_rule", null)])) == 0
}
