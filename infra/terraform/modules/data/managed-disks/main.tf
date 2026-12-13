resource "azurerm_managed_disk" "this" {
  name                          = var.name
  resource_group_name           = var.resource_group_name
  location                      = var.location
  tags                          = var.tags
  storage_account_type          = "Premium_ZRS"
  create_option                 = "Empty"
  disk_size_gb                  = var.size_gib
  network_access_policy         = "DenyAll"
  public_network_access_enabled = false
}
