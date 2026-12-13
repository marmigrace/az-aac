# Synthetic dependency reads only. No Azure sign-in or replication.
mock_provider "azurerm" {}

override_data {
  target = data.azurerm_recovery_services_vault.existing
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-vault/providers/Microsoft.RecoveryServices/vaults/rsv-example", "name" : "rsv-example", "location" : "australiaeast" }
}

override_data {
  target = data.azurerm_resources.inventory["source"]
  values = { "resources" : [{ "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/virtualMachines/vm-example", "location" : "australiaeast", "name" : "vm-example", "resource_group_name" : "rg-source", "type" : "Microsoft.Compute/virtualMachines", "tags" : {} }] }
}

override_data {
  target = data.azurerm_resources.inventory["cache"]
  values = { "resources" : [{ "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-cache/providers/Microsoft.Storage/storageAccounts/stasrcacheexample", "location" : "australiaeast", "name" : "stasrcacheexample", "resource_group_name" : "rg-cache", "type" : "Microsoft.Storage/storageAccounts", "tags" : {} }] }
}

override_data {
  target = data.azurerm_resources.inventory["automation"]
  values = { "resources" : [{ "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-ops/providers/Microsoft.Automation/automationAccounts/aa-example", "location" : "australiaeast", "name" : "aa-example", "resource_group_name" : "rg-ops", "type" : "Microsoft.Automation/automationAccounts", "tags" : {} }] }
}

override_data {
  target = data.azurerm_resource_group.target
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target", "location" : "australiaeast" }
}

override_data {
  target = data.azurerm_virtual_network.existing["source"]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Network/virtualNetworks/vnet-source", "location" : "australiaeast", "subnets" : ["workload"] }
}

override_data {
  target = data.azurerm_virtual_network.existing["target"]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target/providers/Microsoft.Network/virtualNetworks/vnet-target", "location" : "australiaeast", "subnets" : ["workload"] }
}

override_data {
  target = data.azurerm_virtual_network.existing["test"]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.Network/virtualNetworks/vnet-test", "location" : "australiaeast", "subnets" : ["workload"] }
}

override_data {
  target = data.azurerm_network_interface.source
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Network/networkInterfaces/nic-example", "location" : "australiaeast", "virtual_machine_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/virtualMachines/vm-example", "ip_configuration" : [{ "name" : "primary", "subnet_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Network/virtualNetworks/vnet-source/subnets/workload", "private_ip_address_allocation" : "Dynamic", "public_ip_address_id" : "", "primary" : true }] }
}

override_data {
  target = data.azurerm_managed_disk.source["os"]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/disks/os-example", "location" : "australiaeast", "storage_account_type" : "Premium_LRS", "zones" : ["1"], "disk_encryption_set_id" : "" }
}

variables {
  automation_account_id    = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-ops/providers/Microsoft.Automation/automationAccounts/aa-example"
  cache_storage_account_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-cache/providers/Microsoft.Storage/storageAccounts/stasrcacheexample"
  location                 = "australiaeast"
  managed_disks            = { "os" : { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/disks/os-example", "target_disk_type" : "Premium_LRS", "target_replica_disk_type" : "StandardSSD_LRS" } }
  name                     = "asr-example"
  policy                   = { "recovery_point_retention_minutes" : 1440, "application_consistent_snapshot_frequency_minutes" : 240 }
  readiness                = { "support_review_reference" : "synthetic-test-review", "cache_review_reference" : "synthetic-test-review", "network_review_reference" : "synthetic-test-review", "encryption_review_reference" : "synthetic-test-review", "independent_backup_reference" : "synthetic-test-review", "recovery_authority_reference" : "synthetic-test-review" }
  source_vm                = { "virtual_machine_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/virtualMachines/vm-example", "zone" : "1", "network_interface_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Network/networkInterfaces/nic-example", "network_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Network/virtualNetworks/vnet-source" }
  target                   = { "resource_group_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target", "zone" : "2", "network_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target/providers/Microsoft.Network/virtualNetworks/vnet-target", "subnet_name" : "workload", "test_network_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.Network/virtualNetworks/vnet-test", "test_subnet_name" : "workload", "virtual_machine_size" : "Standard_D2s_v5" }
  vault                    = { "name" : "rsv-example", "resource_group_name" : "rg-vault" }
}

run "ASR_STD_001_recovery_topology" {
  command = plan
  assert {
    condition     = azurerm_site_recovery_replicated_vm.this.target_resource_group_id == var.target.resource_group_id && azurerm_site_recovery_replicated_vm.this.target_network_id == var.target.network_id && one(azurerm_site_recovery_replicated_vm.this.network_interface).target_subnet_name == var.target.subnet_name
    error_message = "The planned recovery configuration must preserve the approved profile."
  }
}

run "ASR_STD_002_separate_test_network" {
  command = plan
  assert {
    condition     = azurerm_site_recovery_replicated_vm.this.test_network_id == var.target.test_network_id && one(azurerm_site_recovery_replicated_vm.this.network_interface).failover_test_subnet_name == var.target.test_subnet_name && one(azurerm_site_recovery_replicated_vm.this.network_interface).failover_test_public_ip_address_id == null && one(azurerm_site_recovery_replicated_vm.this.network_interface).recovery_public_ip_address_id == null
    error_message = "The planned recovery configuration must preserve the approved profile."
  }
}

run "ASR_STD_004_cache_and_encryption_mapping" {
  command = plan
  override_data {
    target = data.azurerm_managed_disk.source["os"]
    values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/disks/os-example", "location" : "australiaeast", "storage_account_type" : "Premium_LRS", "zones" : ["1"], "disk_encryption_set_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/diskEncryptionSets/des-source" }
  }
  variables {
    managed_disks = { "os" : { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/disks/os-example", "target_disk_type" : "Premium_LRS", "target_replica_disk_type" : "StandardSSD_LRS", "target_disk_encryption_set_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target/providers/Microsoft.Compute/diskEncryptionSets/des-target" } }
  }
  assert {
    condition     = one(azurerm_site_recovery_replicated_vm.this.managed_disk).target_disk_encryption_set_id == var.managed_disks["os"].target_disk_encryption_set_id && one(azurerm_site_recovery_replicated_vm.this.managed_disk).staging_storage_account_id == var.cache_storage_account_id && one(azurerm_site_recovery_replicated_vm.this.managed_disk).target_disk_type == "Premium_LRS" && one(azurerm_site_recovery_replicated_vm.this.managed_disk).target_replica_disk_type == "StandardSSD_LRS"
    error_message = "The planned recovery configuration must preserve the approved profile."
  }
}

run "ASR_STD_005_same_region_different_zone" {
  command = plan
  assert {
    condition     = azurerm_site_recovery_fabric.this.location == var.location && azurerm_site_recovery_replicated_vm.this.target_zone == "2" && azurerm_site_recovery_replicated_vm.this.target_virtual_machine_size == var.target.virtual_machine_size
    error_message = "The planned recovery configuration must preserve the approved profile."
  }
}

run "ASR_STD_008_explicit_policy" {
  command = plan
  assert {
    condition     = azurerm_site_recovery_replication_policy.this.recovery_point_retention_in_minutes == 1440 && azurerm_site_recovery_replication_policy.this.application_consistent_snapshot_frequency_in_minutes == 240
    error_message = "The planned recovery configuration must preserve the approved profile."
  }
}

run "ASR_STD_014_automatic_agent_updates" {
  command = plan
  assert {
    condition     = one(azurerm_site_recovery_protection_container_mapping.this.automatic_update).enabled && one(azurerm_site_recovery_protection_container_mapping.this.automatic_update).automation_account_id == var.automation_account_id && one(azurerm_site_recovery_protection_container_mapping.this.automatic_update).authentication_type == "SystemAssignedIdentity"
    error_message = "The planned recovery configuration must preserve the approved profile."
  }
}

run "reject_same_zone" {
  command = plan
  variables { target = { "resource_group_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target", "zone" : "1", "network_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target/providers/Microsoft.Network/virtualNetworks/vnet-target", "subnet_name" : "workload", "test_network_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.Network/virtualNetworks/vnet-test", "test_subnet_name" : "workload", "virtual_machine_size" : "Standard_D2s_v5" } }
  expect_failures = [var.target]
}

run "reject_same_resource_group" {
  command = plan
  variables { target = { "resource_group_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source", "zone" : "2", "network_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target/providers/Microsoft.Network/virtualNetworks/vnet-target", "subnet_name" : "workload", "test_network_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.Network/virtualNetworks/vnet-test", "test_subnet_name" : "workload", "virtual_machine_size" : "Standard_D2s_v5" } }
  expect_failures = [var.target]
}

run "reject_test_is_source" {
  command = plan
  variables { target = { "resource_group_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target", "zone" : "2", "network_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target/providers/Microsoft.Network/virtualNetworks/vnet-target", "subnet_name" : "workload", "test_network_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Network/virtualNetworks/vnet-source", "test_subnet_name" : "workload", "virtual_machine_size" : "Standard_D2s_v5" } }
  expect_failures = [var.target]
}

run "reject_test_is_target_case_insensitive" {
  command = plan
  variables { target = { "resource_group_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target", "zone" : "2", "network_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target/providers/Microsoft.Network/virtualNetworks/vnet-target", "subnet_name" : "workload", "test_network_id" : "/SUBSCRIPTIONS/00000000-0000-0000-0000-000000000000/RESOURCEGROUPS/RG-TARGET/PROVIDERS/MICROSOFT.NETWORK/VIRTUALNETWORKS/VNET-TARGET", "test_subnet_name" : "workload", "virtual_machine_size" : "Standard_D2s_v5" } }
  expect_failures = [var.target]
}

run "reject_missing_review" {
  command = plan
  variables { readiness = { "support_review_reference" : "synthetic-test-review", "cache_review_reference" : "", "network_review_reference" : "synthetic-test-review", "encryption_review_reference" : "synthetic-test-review", "independent_backup_reference" : "synthetic-test-review", "recovery_authority_reference" : "synthetic-test-review" } }
  expect_failures = [var.readiness]
}

run "reject_null_review" {
  command = plan
  variables { readiness = { "support_review_reference" : "synthetic-test-review", "cache_review_reference" : null, "network_review_reference" : "synthetic-test-review", "encryption_review_reference" : "synthetic-test-review", "independent_backup_reference" : "synthetic-test-review", "recovery_authority_reference" : "synthetic-test-review" } }
  expect_failures = [var.readiness]
}

run "reject_unsupported_target_disk" {
  command = plan
  variables { managed_disks = { "os" : { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/disks/os-example", "target_disk_type" : "Premium_ZRS", "target_replica_disk_type" : "StandardSSD_LRS" } } }
  expect_failures = [var.managed_disks]
}

run "reject_duplicate_disk" {
  command = plan
  variables { managed_disks = { "os" : { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/disks/os-example", "target_disk_type" : "Premium_LRS", "target_replica_disk_type" : "StandardSSD_LRS" }, "data" : { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/disks/os-example", "target_disk_type" : "Premium_LRS", "target_replica_disk_type" : "StandardSSD_LRS" } } }
  expect_failures = [var.managed_disks]
}

run "reject_invalid_policy" {
  command = plan
  variables { policy = { "recovery_point_retention_minutes" : 60, "application_consistent_snapshot_frequency_minutes" : 240 } }
  expect_failures = [var.policy]
}

run "reject_invalid_vm" {
  command = plan
  variables { source_vm = { "virtual_machine_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/virtualMachineScaleSets/example", "zone" : "1", "network_interface_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Network/networkInterfaces/nic-example", "network_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Network/virtualNetworks/vnet-source" } }
  expect_failures = [var.source_vm]
}

run "reject_cross_region" {
  command = plan
  override_data {
    target = data.azurerm_resource_group.target
    values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target", "location" : "australiasoutheast" }
  }

  expect_failures = [azurerm_site_recovery_fabric.this]
}

run "reject_missing_test_subnet" {
  command = plan
  override_data {
    target = data.azurerm_virtual_network.existing["test"]
    values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.Network/virtualNetworks/vnet-test", "location" : "australiaeast", "subnets" : [] }
  }

  expect_failures = [azurerm_site_recovery_fabric.this]
}

run "reject_wrong_nic_owner" {
  command = plan
  override_data {
    target = data.azurerm_network_interface.source
    values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Network/networkInterfaces/nic-example", "location" : "australiaeast", "virtual_machine_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/virtualMachines/vm-example-wrong", "ip_configuration" : [{ "name" : "primary", "subnet_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Network/virtualNetworks/vnet-source/subnets/workload", "public_ip_address_id" : "" }] }
  }

  expect_failures = [azurerm_site_recovery_fabric.this]
}

run "reject_zrs_source_disk" {
  command = plan
  override_data {
    target = data.azurerm_managed_disk.source["os"]
    values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/disks/os-example", "location" : "australiaeast", "storage_account_type" : "Premium_ZRS", "zones" : ["1"], "disk_encryption_set_id" : "" }
  }

  expect_failures = [azurerm_site_recovery_fabric.this]
}

run "reject_wrong_disk_zone" {
  command = plan
  override_data {
    target = data.azurerm_managed_disk.source["os"]
    values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/disks/os-example", "location" : "australiaeast", "storage_account_type" : "Premium_LRS", "zones" : ["3"], "disk_encryption_set_id" : "" }
  }

  expect_failures = [azurerm_site_recovery_fabric.this]
}

run "reject_unresolved_cache" {
  command = plan
  override_data {
    target = data.azurerm_resources.inventory["cache"]
    values = { "resources" : [] }
  }

  expect_failures = [azurerm_site_recovery_fabric.this]
}


run "reject_cmk_without_target_encryption_set" {
  command = plan
  override_data {
    target = data.azurerm_managed_disk.source["os"]
    values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/disks/os-example", "location" : "australiaeast", "storage_account_type" : "Premium_LRS", "zones" : ["1"], "disk_encryption_set_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/diskEncryptionSets/des-source" }
  }
  expect_failures = [azurerm_site_recovery_fabric.this]
}
