# Synthetic values for plan-only mocks. The version, key bytes and IDs are not live inputs.
mock_provider "azurerm" {}

variables {
  name                = "vmss-example-test-aue-001"
  location            = "australiaeast"
  resource_group_name = "rg-example-test-aue-001"
  subnet_id           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001/subnets/snet-example-test-aue-001"
  identity_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.ManagedIdentity/userAssignedIdentities/id-example-test-aue-001"
  tags = {
    cost_centre         = "example"
    owner               = "platform"
    environment         = "test"
    data_classification = "public"
  }
  size           = "Standard_D2s_v5"
  admin_username = "exampleops"
  ssh_public_key = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIPwwF59TKBelmlw05ey1iIxqwitwGN+AmRYRYACcfoo0"
  image_version  = "22.04.202501010"
  zones          = ["1", "2"]
  capacity       = { minimum = 2, desired = 3, maximum = 5 }
}

run "VMSS_STD_001_flexible_resource" {
  command = plan
  assert {
    condition     = azurerm_orchestrated_virtual_machine_scale_set.this.sku_name == var.size && azurerm_orchestrated_virtual_machine_scale_set.this.platform_fault_domain_count == 1
    error_message = "Use Flexible orchestration with maximum spreading."
  }
}

run "VMSS_STD_002_disposable_disks" {
  command = plan
  assert {
    condition     = length(azurerm_orchestrated_virtual_machine_scale_set.this.data_disk) == 0 && azurerm_orchestrated_virtual_machine_scale_set.this.os_disk[0].storage_account_type == "StandardSSD_LRS" && azurerm_orchestrated_virtual_machine_scale_set.this.os_disk[0].caching == "ReadWrite" && length(azurerm_orchestrated_virtual_machine_scale_set.this.os_disk[0].diff_disk_settings) == 0
    error_message = "No retained data disks belong to the instance model."
  }
}

run "VMSS_STD_003_private_network" {
  command = plan
  assert {
    condition     = one(azurerm_orchestrated_virtual_machine_scale_set.this.network_interface).primary && one(one(azurerm_orchestrated_virtual_machine_scale_set.this.network_interface).ip_configuration).primary && one(one(azurerm_orchestrated_virtual_machine_scale_set.this.network_interface).ip_configuration).subnet_id == var.subnet_id && length(one(one(azurerm_orchestrated_virtual_machine_scale_set.this.network_interface).ip_configuration).public_ip_address) == 0
    error_message = "Use one primary private interface with no public IP."
  }
}

run "VMSS_STD_003_key_only" {
  command = plan
  assert {
    condition     = azurerm_orchestrated_virtual_machine_scale_set.this.os_profile[0].linux_configuration[0].disable_password_authentication && one(azurerm_orchestrated_virtual_machine_scale_set.this.os_profile[0].linux_configuration[0].admin_ssh_key).public_key == var.ssh_public_key && azurerm_orchestrated_virtual_machine_scale_set.this.os_profile[0].linux_configuration[0].admin_username == var.admin_username
    error_message = "Use a named bootstrap administrator with a public key."
  }
}

run "VMSS_STD_003_reject_invalid_network" {
  command = plan
  variables {
    subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/networkInterfaces/nic-example-test-aue-001"
  }
  expect_failures = [var.subnet_id]
}

run "VMSS_STD_005_workload_identity" {
  command = plan
  assert {
    condition     = azurerm_orchestrated_virtual_machine_scale_set.this.identity[0].type == "UserAssigned" && one(azurerm_orchestrated_virtual_machine_scale_set.this.identity[0].identity_ids) == var.identity_id
    error_message = "Attach only the requested identity."
  }
}

run "VMSS_STD_006_encrypt_host" {
  command = plan
  assert {
    condition     = azurerm_orchestrated_virtual_machine_scale_set.this.encryption_at_host_enabled
    error_message = "Encrypt at host on every instance."
  }
}

run "VMSS_STD_007_spread" {
  command = plan
  variables {
    zones    = ["1", "2", "3"]
    capacity = { minimum = 3, desired = 3, maximum = 3 }
  }
  assert {
    condition     = toset(azurerm_orchestrated_virtual_machine_scale_set.this.zones) == toset(["1", "2", "3"]) && azurerm_orchestrated_virtual_machine_scale_set.this.zone_balance
    error_message = "Request balanced placement in the selected zones."
  }
}

run "VMSS_STD_007_reject_same_zone" {
  command = plan
  variables {
    zones = ["1", "1"]
  }
  expect_failures = [var.zones]
}

run "VMSS_STD_007_reject_insufficient_minimum" {
  command = plan
  variables {
    zones = ["1", "2", "3"]
  }
  expect_failures = [azurerm_orchestrated_virtual_machine_scale_set.this]
}

run "VMSS_STD_008_manual_capacity" {
  command = plan
  assert {
    condition     = azurerm_orchestrated_virtual_machine_scale_set.this.instances == 3 && length(azurerm_orchestrated_virtual_machine_scale_set.this.automatic_instance_repair) == 0 && azurerm_orchestrated_virtual_machine_scale_set.this.priority == "Regular"
    error_message = "Set manual capacity without automatic replacement or Spot eviction. Check external autoscale separately."
  }
}

run "VMSS_STD_009_capacity_2" {
  command = plan
  variables {
    capacity = { minimum = 2, desired = 2, maximum = 100 }
  }
  assert {
    condition     = azurerm_orchestrated_virtual_machine_scale_set.this.instances == 2 && output.instances == 2
    error_message = "Apply each permitted boundary to the model."
  }
}

run "VMSS_STD_009_capacity_100" {
  command = plan
  variables {
    capacity = { minimum = 2, desired = 100, maximum = 100 }
  }
  assert {
    condition     = azurerm_orchestrated_virtual_machine_scale_set.this.instances == 100 && output.instances == 100
    error_message = "Apply each permitted boundary to the model."
  }
}

run "VMSS_STD_009_reject_below_min" {
  command = plan
  variables {
    capacity = { minimum = 3, desired = 2, maximum = 6 }
  }
  expect_failures = [var.capacity]
}

run "VMSS_STD_009_reject_above_max" {
  command = plan
  variables {
    capacity = { minimum = 2, desired = 4, maximum = 3 }
  }
  expect_failures = [var.capacity]
}

run "VMSS_STD_009_reject_fraction" {
  command = plan
  variables {
    capacity = { minimum = 2, desired = 3, maximum = 3.5 }
  }
  expect_failures = [var.capacity]
}

run "VMSS_STD_009_reject_oversize" {
  command = plan
  variables {
    capacity = { minimum = 2, desired = 3, maximum = 101 }
  }
  expect_failures = [var.capacity]
}

run "VMSS_STD_010_binary_health" {
  command = plan
  assert {
    condition     = one(azurerm_orchestrated_virtual_machine_scale_set.this.extension).publisher == "Microsoft.ManagedServices" && one(azurerm_orchestrated_virtual_machine_scale_set.this.extension).type == "ApplicationHealthLinux" && one(azurerm_orchestrated_virtual_machine_scale_set.this.extension).type_handler_version == "1.0" && jsondecode(one(azurerm_orchestrated_virtual_machine_scale_set.this.extension).settings) == { protocol = "http", port = 8080, requestPath = "/health" } && azurerm_orchestrated_virtual_machine_scale_set.this.os_profile[0].linux_configuration[0].provision_vm_agent
    error_message = "The agent must probe the local application endpoint."
  }
}

run "VMSS_STD_012_manual_stages" {
  command = plan
  assert {
    condition     = azurerm_orchestrated_virtual_machine_scale_set.this.upgrade_mode == "Manual" && length(azurerm_orchestrated_virtual_machine_scale_set.this.rolling_upgrade_policy) == 0
    error_message = "Do not start an automated model rollout."
  }
}

run "VMSS_STD_013_rollback_image" {
  command = plan
  assert {
    condition     = output.image_urn == "Canonical:0001-com-ubuntu-server-jammy:22_04-lts-gen2:22.04.202501010"
    error_message = "Preserve the exact image reference for a rollback."
  }
}

run "VMSS_STD_013_reject_moving_image" {
  command = plan
  variables {
    image_version = "latest"
  }
  expect_failures = [var.image_version]
}

run "VMSS_STD_015_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_orchestrated_virtual_machine_scale_set.this.tags == var.tags && one(azurerm_orchestrated_virtual_machine_scale_set.this.network_interface).tags == var.tags
    error_message = "Copy all required cost tags at creation."
  }
}

run "VMSS_STD_015_reject_blank_cost_centre" {
  command = plan
  variables {
    tags = { cost_centre = "  ", owner = "team", environment = "test", data_classification = "public" }
  }
  expect_failures = [var.tags]
}

run "VMSS_STD_015_reject_missing_tags" {
  command = plan
  variables {
    tags = {}
  }
  expect_failures = [var.tags]
}
