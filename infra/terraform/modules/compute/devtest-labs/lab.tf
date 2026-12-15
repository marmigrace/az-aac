resource "azurerm_dev_test_lab" "managed" {
  count               = var.new_lab == null ? 0 : 1
  name                = var.name
  location            = var.location
  resource_group_name = var.resource_group_name
  tags                = var.tags
}

resource "azurerm_dev_test_virtual_network" "private" {
  count               = var.new_lab == null ? 0 : 1
  name                = "${var.name}-private"
  lab_name            = azurerm_dev_test_lab.managed[0].name
  resource_group_name = var.resource_group_name
  tags                = var.tags

  subnet {
    use_in_virtual_machine_creation = "Allow"
    use_public_ip_address           = "Deny"
  }
}

resource "azurerm_dev_test_policy" "limit" {
  for_each = var.new_lab == null ? {} : {
    LabVmCount          = tostring(var.new_lab.max_vms)
    UserOwnedLabVmCount = "1"
    LabVmSize           = jsonencode([var.new_lab.vm_size])
  }
  name                = each.key
  lab_name            = azurerm_dev_test_lab.managed[0].name
  resource_group_name = var.resource_group_name
  policy_set_name     = "default"
  evaluator_type      = each.key == "LabVmSize" ? "AllowedValuesPolicy" : "MaxValuePolicy"
  threshold           = each.value
  tags                = var.tags
}

resource "azurerm_dev_test_linux_virtual_machine" "disposable" {
  count                      = var.new_lab == null ? 0 : 1
  name                       = var.new_lab.vm_name
  location                   = var.location
  resource_group_name        = var.resource_group_name
  lab_name                   = azurerm_dev_test_lab.managed[0].name
  lab_virtual_network_id     = azurerm_dev_test_virtual_network.private[0].id
  lab_subnet_name            = azurerm_dev_test_virtual_network.private[0].subnet[0].name
  disallow_public_ip_address = true
  allow_claim                = false
  size                       = var.new_lab.vm_size
  storage_type               = "Standard"
  username                   = var.new_lab.admin_username
  ssh_key                    = var.new_lab.ssh_public_key
  tags                       = var.tags

  gallery_image_reference {
    publisher = var.new_lab.image.publisher
    offer     = var.new_lab.image.offer
    sku       = var.new_lab.image.sku
    version   = var.new_lab.image.version
  }

  depends_on = [azurerm_dev_test_policy.limit, azurerm_dev_test_schedule.this]
}
