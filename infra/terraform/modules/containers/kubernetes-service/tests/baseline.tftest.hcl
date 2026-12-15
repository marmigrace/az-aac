# IDs are placeholders. Mock providers make no Azure calls.
#
# The Azure Verified Module does not output the cluster's or node pools'
# settings, so a terraform test cannot assert them. Runs named AKS_STD_... here
# prove only that an input is rejected. The planned settings for AKS-STD-001,
# 002, 003, 004, 005, 008 and 009 are asserted by
# infra/policy-as-code/opa/tests/test_aks_planned_cluster.py.
mock_provider "azapi" {}
mock_provider "random" {}

variables {
  name                   = "aks-example-test-example-region-001"
  parent_id              = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001"
  location               = "example-region"
  node_subnet_id         = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-example-region-001/subnets/snet-aks-test-example-region-001"
  identity_id            = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-example-test-example-region-001"
  admin_group_object_ids = ["00000000-0000-0000-0000-000000000000"]
  outbound_type          = "userDefinedRouting"
  system_node_pool       = { vm_size = "example-size" }
  user_node_pool         = { vm_size = "example-size" }
  tags = {
    cost_centre         = "shared"
    owner               = "team"
    environment         = "test"
    data_classification = "internal"
  }
}

run "secure_defaults" {
  command = plan
  assert {
    condition = (
      local.api_server_access_profile.enable_private_cluster == true &&
      local.api_server_access_profile.enable_private_cluster_public_fqdn == false &&
      local.api_server_access_profile.disable_run_command == true &&
      local.aad_profile.managed == true &&
      local.aad_profile.enable_azure_rbac == true
    )
    error_message = "The API server must be private and use Microsoft Entra with Azure RBAC."
  }
  assert {
    condition = (
      local.network_profile.network_plugin == "azure" &&
      local.network_profile.network_plugin_mode == "overlay" &&
      local.network_profile.network_dataplane == "cilium" &&
      local.network_profile.network_policy == "cilium" &&
      local.network_profile.outbound_type == "userDefinedRouting"
    )
    error_message = "Use Azure CNI overlay with Cilium and the chosen outbound path."
  }
  assert {
    condition = (
      local.system_pool.mode == "System" &&
      local.system_pool.node_taints == tolist(["CriticalAddonsOnly=true:NoSchedule"]) &&
      local.system_pool.enable_node_public_ip == false &&
      local.system_pool.vnet_subnet_id == var.node_subnet_id &&
      local.system_pool.min_count == 3 &&
      local.user_pool.mode == "User" &&
      local.user_pool.min_count == 2 &&
      length(local.system_pool.availability_zones) == 3 &&
      local.system_pool.os_sku == "Ubuntu" &&
      local.user_pool.os_sku == "Ubuntu"
    )
    error_message = "Separate zonal system and user pools without public IPs."
  }
  assert {
    condition     = var.enable_telemetry == false && var.sku_tier == "Standard"
    error_message = "Telemetry is off and the tier has an uptime SLA by default."
  }
  assert {
    condition     = local.auto_upgrade_profile.upgrade_channel == "stable" && local.auto_upgrade_profile.node_os_upgrade_channel == "NodeImage"
    error_message = "Use the stable cluster channel and the NodeImage node OS channel."
  }
}

run "AKS_STD_003_free_tier_rejected" {
  command = plan
  variables { sku_tier = "Free" }
  expect_failures = [var.sku_tier]
}

run "AKS_STD_002_no_admin_group_rejected" {
  command = plan
  variables { admin_group_object_ids = [] }
  expect_failures = [var.admin_group_object_ids]
}

run "bad_outbound" {
  command = plan
  variables { outbound_type = "none-chosen" }
  expect_failures = [var.outbound_type]
}

run "managed_nat_gateway_rejected" {
  command = plan
  variables { outbound_type = "managedNATGateway" }
  expect_failures = [var.outbound_type]
}

run "AKS_STD_004_one_user_node_rejected" {
  command = plan
  variables { user_node_pool = { vm_size = "example-size", min_count = 1 } }
  expect_failures = [var.user_node_pool]
}

run "AKS_STD_004_two_system_nodes_rejected" {
  command = plan
  variables { system_node_pool = { vm_size = "example-size", min_count = 2 } }
  expect_failures = [var.system_node_pool]
}

run "bad_subnet" {
  command = plan
  variables { node_subnet_id = "example" }
  expect_failures = [var.node_subnet_id]
}

run "AKS_STD_004_one_system_node_rejected" {
  command = plan
  variables { system_node_pool = { vm_size = "example-size", min_count = 1 } }
  expect_failures = [var.system_node_pool]
}

run "AKS_STD_008_missing_tag_rejected" {
  command = plan
  variables { tags = { owner = "team" } }
  expect_failures = [var.tags]
}

run "diagnostics_leave_out_kube_audit_by_default" {
  command = plan
  variables {
    diagnostic_settings = {
      example = { workspace_resource_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001" }
    }
  }
  assert {
    condition = (
      contains(var.diagnostic_settings["example"].log_categories, "kube-audit-admin") &&
      !contains(var.diagnostic_settings["example"].log_categories, "kube-audit") &&
      length(var.diagnostic_settings["example"].log_groups) == 0
    )
    error_message = "The default must select categories without kube-audit."
  }
}

run "diagnostics_categories_and_groups_rejected" {
  command = plan
  variables {
    diagnostic_settings = {
      example = {
        log_groups            = ["allLogs"]
        workspace_resource_id = "/subscriptions/mock-subscription/resourceGroups/rg-example-test-example-region-001/providers/Microsoft.OperationalInsights/workspaces/log-example-test-example-region-001"
      }
    }
  }
  expect_failures = [var.diagnostic_settings]
}

run "AKS_STD_015_three_system_nodes" {
  command = plan
  assert {
    condition     = local.system_pool.mode == "System" && local.system_pool.min_count >= 3 && local.system_pool.count_of >= 3
    error_message = "Keep at least three nodes in the system node pool."
  }
}

run "AKS_STD_016_two_user_nodes" {
  command = plan
  assert {
    condition     = local.user_pool.mode == "User" && local.user_pool.min_count >= 2 && local.user_pool.count_of >= 2
    error_message = "Keep at least two nodes in the user node pool."
  }
}

run "AKS_STD_017_critical_addons_taint" {
  command = plan
  assert {
    condition     = contains(local.system_pool.node_taints, "CriticalAddonsOnly=true:NoSchedule")
    error_message = "Taint the system node pool with CriticalAddonsOnly."
  }
}

run "AKS_STD_018_zonal_pools" {
  command = plan
  variables { availability_zones = ["1", "2"] }
  assert {
    condition     = local.system_pool.availability_zones == var.availability_zones && local.user_pool.availability_zones == var.availability_zones
    error_message = "Pass the zones to both node pools."
  }
}

run "AKS_STD_019_node_os_upgrade_channel" {
  command = plan
  assert {
    condition     = local.auto_upgrade_profile.node_os_upgrade_channel == "NodeImage"
    error_message = "Set the node OS upgrade channel."
  }
}

run "AKS_STD_022_not_kubenet" {
  command = plan
  assert {
    condition     = local.network_profile.network_plugin == "azure" && local.network_profile.network_plugin_mode == "overlay"
    error_message = "Use Azure CNI overlay, not kubenet."
  }
}

run "AKS_STD_036_network_policy" {
  command = plan
  assert {
    condition     = local.network_profile.network_policy == "cilium" && local.network_profile.network_dataplane == "cilium"
    error_message = "Enforce network policy with Cilium."
  }
}
