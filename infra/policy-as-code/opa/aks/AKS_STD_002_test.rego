package aks.guardrails

import rego.v1

test_aks_std_002_local_accounts_must_be_disabled if {
	weak := patched(cluster, "/change/after/body/properties/disableLocalAccounts", false)
	count(denials("AKS-STD-002", [weak])) == 1
}

test_aks_std_002_entra_and_azure_rbac_are_required if {
	every flag in ["managed", "enableAzureRBAC"] {
		path := sprintf("/change/after/body/properties/aadProfile/%s", [flag])
		count(denials("AKS-STD-002", [patched(cluster, path, false)])) == 1
	}
	count(denials("AKS-STD-002", [cluster])) == 0
}
