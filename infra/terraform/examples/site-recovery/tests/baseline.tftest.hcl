# Synthetic dependency reads only. No Azure resources are created.
mock_provider "azurerm" {}

override_data {
  target = module.site_recovery.data.azurerm_recovery_services_vault.existing
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-vault/providers/Microsoft.RecoveryServices/vaults/rsv-example", "name" : "rsv-example", "location" : "australiaeast" }
}

override_data {
  target = module.site_recovery.data.azurerm_resources.inventory["source"]
  values = { "resources" : [{ "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/virtualMachines/vm-example", "location" : "australiaeast", "name" : "vm-example", "resource_group_name" : "rg-source", "type" : "Microsoft.Compute/virtualMachines", "tags" : {} }] }
}

override_data {
  target = module.site_recovery.data.azurerm_resources.inventory["cache"]
  values = { "resources" : [{ "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-cache/providers/Microsoft.Storage/storageAccounts/stasrcacheexample", "location" : "australiaeast", "name" : "stasrcacheexample", "resource_group_name" : "rg-cache", "type" : "Microsoft.Storage/storageAccounts", "tags" : {} }] }
}

override_data {
  target = module.site_recovery.data.azurerm_resources.inventory["automation"]
  values = { "resources" : [{ "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-ops/providers/Microsoft.Automation/automationAccounts/aa-example", "location" : "australiaeast", "name" : "aa-example", "resource_group_name" : "rg-ops", "type" : "Microsoft.Automation/automationAccounts", "tags" : {} }] }
}

override_data {
  target = module.site_recovery.data.azurerm_resource_group.target
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target", "location" : "australiaeast" }
}

override_data {
  target = module.site_recovery.data.azurerm_virtual_network.existing["source"]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Network/virtualNetworks/vnet-source", "location" : "australiaeast", "subnets" : ["workload"] }
}

override_data {
  target = module.site_recovery.data.azurerm_virtual_network.existing["target"]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-target/providers/Microsoft.Network/virtualNetworks/vnet-target", "location" : "australiaeast", "subnets" : ["workload"] }
}

override_data {
  target = module.site_recovery.data.azurerm_virtual_network.existing["test"]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-test/providers/Microsoft.Network/virtualNetworks/vnet-test", "location" : "australiaeast", "subnets" : ["workload"] }
}

override_data {
  target = module.site_recovery.data.azurerm_network_interface.source
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Network/networkInterfaces/nic-example", "location" : "australiaeast", "virtual_machine_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/virtualMachines/vm-example", "ip_configuration" : [{ "name" : "primary", "subnet_id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Network/virtualNetworks/vnet-source/subnets/workload", "private_ip_address_allocation" : "Dynamic", "public_ip_address_id" : "", "primary" : true }] }
}

override_data {
  target = module.site_recovery.data.azurerm_managed_disk.source["os"]
  values = { "id" : "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-source/providers/Microsoft.Compute/disks/os-example", "location" : "australiaeast", "storage_account_type" : "Premium_LRS", "zones" : ["1"], "disk_encryption_set_id" : "" }
}

variables {
  subscription_id          = "00000000-0000-0000-0000-000000000000"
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

run "ASR_STD_005_example_wires_module" {
  command = plan
  assert {
    condition = (
      output.replication_configuration.source_vm_id == var.source_vm.virtual_machine_id &&
      output.replication_configuration.target_resource_group_id == var.target.resource_group_id &&
      output.replication_configuration.target_zone == var.target.zone &&
      output.replication_configuration.target_network_id == var.target.network_id &&
      output.replication_configuration.test_network_id == var.target.test_network_id &&
      output.replication_configuration.retention_minutes == var.policy.recovery_point_retention_minutes &&
      output.replication_configuration.snapshot_frequency_minutes == var.policy.application_consistent_snapshot_frequency_minutes &&
      output.replication_configuration.automatic_updates_enabled
    )
    error_message = "The example must preserve source, placement, policy and automatic-update settings in the planned module resources."
  }
}
