# Synthetic values for plan-only mocks. The version, key bytes and IDs are not live inputs.
mock_provider "azurerm" {
  mock_data "azurerm_network_interface" {
    defaults = {
      id       = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/networkInterfaces/nic-example-test-aue-001"
      location = "australiaeast"
      ip_configuration = [{
        name                                = "primary"
        subnet_id                           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001/subnets/snet-example-test-aue-001"
        public_ip_address_id                = ""
        load_balancer_inbound_nat_rules_ids = []
      }]
    }
  }
}

variables {
  name                = "vm-example-test-aue-001"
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
  size                 = "Standard_D2s_v5"
  admin_username       = "exampleops"
  ssh_public_key       = "ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIPwwF59TKBelmlw05ey1iIxqwitwGN+AmRYRYACcfoo0"
  image_version        = "22.04.202501010"
  zone                 = "1"
  network_interface_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/networkInterfaces/nic-example-test-aue-001"
}

run "VM_STD_001_disposable_os_only" {
  command = plan
  assert {
    condition     = azurerm_linux_virtual_machine.this.os_disk[0].storage_account_type == "StandardSSD_LRS" && azurerm_linux_virtual_machine.this.os_disk[0].caching == "ReadWrite" && length(azurerm_linux_virtual_machine.this.os_disk[0].diff_disk_settings) == 0
    error_message = "Use the managed OS disk profile. Retained data is out of scope."
  }
}

run "VM_STD_003_encrypt_host" {
  command = plan
  assert {
    condition     = azurerm_linux_virtual_machine.this.encryption_at_host_enabled && azurerm_linux_virtual_machine.this.secure_boot_enabled && azurerm_linux_virtual_machine.this.vtpm_enabled
    error_message = "Require encryption at host, secure boot and a virtual trusted platform module."
  }
}

run "VM_STD_004_private_nic" {
  command = plan
  assert {
    condition     = one(azurerm_linux_virtual_machine.this.network_interface_ids) == var.network_interface_id
    error_message = "Use only the checked external interface."
  }
}

run "VM_STD_004_reject_public_ip" {
  command = plan
  override_data {
    target = data.azurerm_network_interface.attached
    values = {
      id       = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/networkInterfaces/nic-example-test-aue-001"
      location = "australiaeast"
      ip_configuration = [{
        name                                = "primary"
        subnet_id                           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001/subnets/snet-example-test-aue-001"
        public_ip_address_id                = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/publicIPAddresses/pip-example"
        load_balancer_inbound_nat_rules_ids = []
      }]
    }
  }
  expect_failures = [data.azurerm_network_interface.attached]
}

run "VM_STD_004_reject_secondary_public_ip" {
  command = plan
  override_data {
    target = data.azurerm_network_interface.attached
    values = {
      id       = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/networkInterfaces/nic-example-test-aue-001"
      location = "australiaeast"
      ip_configuration = [{
        name                                = "primary"
        subnet_id                           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001/subnets/snet-example-test-aue-001"
        public_ip_address_id                = ""
        load_balancer_inbound_nat_rules_ids = []
        }, {
        name                                = "secondary"
        subnet_id                           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001/subnets/snet-example-test-aue-001"
        public_ip_address_id                = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/publicIPAddresses/pip-example"
        load_balancer_inbound_nat_rules_ids = []
      }]
    }
  }
  expect_failures = [data.azurerm_network_interface.attached]
}

# Simulates a reported rule. AzureRM 4.81.0 omits this field in live interface reads.
run "VM_STD_004_reject_inbound_nat" {
  command = plan
  override_data {
    target = data.azurerm_network_interface.attached
    values = {
      id       = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/networkInterfaces/nic-example-test-aue-001"
      location = "australiaeast"
      ip_configuration = [{
        name                                = "primary"
        subnet_id                           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001/subnets/snet-example-test-aue-001"
        public_ip_address_id                = ""
        load_balancer_inbound_nat_rules_ids = ["example-rule"]
      }]
    }
  }
  expect_failures = [data.azurerm_network_interface.attached]
}

run "VM_STD_004_reject_other_subnet" {
  command = plan
  override_data {
    target = data.azurerm_network_interface.attached
    values = {
      id       = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/networkInterfaces/nic-example-test-aue-001"
      location = "australiaeast"
      ip_configuration = [{
        name                                = "primary"
        subnet_id                           = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-aue-001/subnets/snet-example-test-aue-001-other"
        public_ip_address_id                = ""
        load_balancer_inbound_nat_rules_ids = []
      }]
    }
  }
  expect_failures = [data.azurerm_network_interface.attached]
}

run "VM_STD_006_key_only" {
  command = plan
  assert {
    condition     = azurerm_linux_virtual_machine.this.disable_password_authentication && one(azurerm_linux_virtual_machine.this.admin_ssh_key).public_key == var.ssh_public_key && one(azurerm_linux_virtual_machine.this.admin_ssh_key).username == azurerm_linux_virtual_machine.this.admin_username && azurerm_linux_virtual_machine.this.admin_username == var.admin_username
    error_message = "Use only the named bootstrap account and public key."
  }
}

run "VM_STD_006_reject_password" {
  command = plan
  variables {
    ssh_public_key = "example"
  }
  expect_failures = [var.ssh_public_key]
}

run "VM_STD_007_workload_identity" {
  command = plan
  assert {
    condition     = azurerm_linux_virtual_machine.this.identity[0].type == "UserAssigned" && one(azurerm_linux_virtual_machine.this.identity[0].identity_ids) == var.identity_id
    error_message = "Attach only the requested identity."
  }
}

run "VM_STD_007_reject_network_identity" {
  command = plan
  variables {
    identity_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-aue-001/providers/Microsoft.Network/networkInterfaces/nic-example-test-aue-001"
  }
  expect_failures = [var.identity_id]
}

run "VM_STD_008_single_zone" {
  command = plan
  variables {
    zone = "3"
  }
  assert {
    condition     = azurerm_linux_virtual_machine.this.zone == "3" && output.zone == "3" && output.location == "australiaeast"
    error_message = "Expose the selected zone and region for recovery."
  }
}

run "VM_STD_008_reject_zone_four" {
  command = plan
  variables {
    zone = "4"
  }
  expect_failures = [var.zone]
}

run "VM_STD_011_boot_diagnostics" {
  command = plan
  assert {
    condition     = length(azurerm_linux_virtual_machine.this.boot_diagnostics) == 1 && azurerm_linux_virtual_machine.this.provision_vm_agent
    error_message = "Expose boot diagnostics and provision the agent. A guest alert still needs a test."
  }
}

run "VM_STD_014_pinned_image" {
  command = plan
  assert {
    condition     = output.image_urn == "Canonical:0001-com-ubuntu-server-jammy:22_04-lts-gen2:22.04.202501010" && azurerm_linux_virtual_machine.this.size == var.size
    error_message = "Pin the exact approved image and size."
  }
}

run "VM_STD_014_reject_moving_version" {
  command = plan
  variables {
    image_version = "latest"
  }
  expect_failures = [var.image_version]
}

run "VM_STD_016_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_linux_virtual_machine.this.tags == var.tags
    error_message = "Copy all required cost tags at creation."
  }
}

run "VM_STD_016_reject_blank_cost_centre" {
  command = plan
  variables {
    tags = { cost_centre = "  ", owner = "team", environment = "test", data_classification = "public" }
  }
  expect_failures = [var.tags]
}

run "VM_STD_016_reject_missing_tags" {
  command = plan
  variables {
    tags = {}
  }
  expect_failures = [var.tags]
}
