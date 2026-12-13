mock_provider "azurerm" {}

variables {
  name                = "lab-example-test-aue-001"
  resource_group_name = "rg-example-test-aue-001"
  location            = "australiaeast"
  shutdown_utc        = "1900"
  tags = {
    cost_centre         = "example"
    owner               = "platform"
    environment         = "test"
    data_classification = "public"
  }
  # Synthetic key-shaped text. Never use these values for a deployment.
  new_lab = {
    vm_name        = "disposable-linux"
    vm_size        = "Standard_D2s_v5"
    max_vms        = 3
    admin_username = "laboperator"
    ssh_public_key = "ssh-rsa AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
    image = {
      publisher = "Canonical"
      offer     = "ubuntu-24_04-lts"
      sku       = "server"
      version   = "24.04.202601010"
    }
  }
}

run "DTL_STD_001_private_network" {
  command = plan
  assert {
    condition = (
      azurerm_dev_test_virtual_network.private[0].subnet[0].use_public_ip_address == "Deny" &&
      length(azurerm_dev_test_virtual_network.private[0].subnet[0].shared_public_ip_address) == 0 &&
      azurerm_dev_test_linux_virtual_machine.disposable[0].disallow_public_ip_address &&
      !azurerm_dev_test_linux_virtual_machine.disposable[0].allow_claim &&
      length(azurerm_dev_test_linux_virtual_machine.disposable[0].inbound_nat_rule) == 0
    )
    error_message = "Do not expose the VM through a public IP or shared inbound port."
  }
}

run "DTL_STD_008_pin_image" {
  command = plan
  assert {
    condition     = azurerm_dev_test_linux_virtual_machine.disposable[0].gallery_image_reference[0].version == "24.04.202601010"
    error_message = "Preserve the reviewed image version."
  }
}

run "DTL_STD_010_spending_limits" {
  command = plan
  assert {
    condition = (
      azurerm_dev_test_policy.limit["LabVmCount"].threshold == "3" &&
      azurerm_dev_test_policy.limit["UserOwnedLabVmCount"].threshold == "1" &&
      azurerm_dev_test_policy.limit["LabVmSize"].threshold == jsonencode([azurerm_dev_test_linux_virtual_machine.disposable[0].size]) &&
      azurerm_dev_test_policy.limit["LabVmSize"].evaluator_type == "AllowedValuesPolicy"
    )
    error_message = "Limit the whole lab, each user and the allowed VM size."
  }
}

run "schedule_only" {
  command = plan
  variables { new_lab = null }
  assert {
    condition     = length(azurerm_dev_test_lab.managed) == 0 && length(azurerm_dev_test_policy.limit) == 0 && output.managed_lab == null
    error_message = "Do not create lab resources for existing callers."
  }
}

run "reject_fractional_limit" {
  command = plan
  variables { new_lab = merge(var.new_lab, { max_vms = 1.5 }) }
  expect_failures = [var.new_lab]
}

run "reject_missing_key" {
  command = plan
  variables { new_lab = merge(var.new_lab, { ssh_public_key = "" }) }
  expect_failures = [var.new_lab]
}

run "reject_floating_image" {
  command = plan
  variables { new_lab = merge(var.new_lab, { image = merge(var.new_lab.image, { version = "latest" }) }) }
  expect_failures = [var.new_lab]
}

run "reject_root_user" {
  command = plan
  variables { new_lab = merge(var.new_lab, { admin_username = "root" }) }
  expect_failures = [var.new_lab]
}
