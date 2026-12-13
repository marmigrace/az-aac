resource "azurerm_databricks_workspace" "this" {
  name                                  = var.name
  resource_group_name                   = var.resource_group_name
  location                              = var.location
  tags                                  = var.tags
  sku                                   = "premium"
  public_network_access_enabled         = false
  network_security_group_rules_required = "NoAzureDatabricksRules"
  default_storage_firewall_enabled      = true
  access_connector_id                   = var.access_connector_id
  infrastructure_encryption_enabled     = true

  custom_parameters {
    no_public_ip                                         = true
    storage_account_sku_name                             = "Standard_ZRS"
    virtual_network_id                                   = var.virtual_network_id
    public_subnet_name                                   = var.host_subnet_name
    private_subnet_name                                  = var.container_subnet_name
    public_subnet_network_security_group_association_id  = "${var.virtual_network_id}/subnets/${var.host_subnet_name}"
    private_subnet_network_security_group_association_id = "${var.virtual_network_id}/subnets/${var.container_subnet_name}"
  }
}

resource "azurerm_private_endpoint" "service" {
  name                = "pep-${var.name}"
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
  subnet_id           = var.private_endpoint_subnet_id
  private_service_connection {
    name                           = "psc-${var.name}"
    is_manual_connection           = false
    private_connection_resource_id = azurerm_databricks_workspace.this.id
    subresource_names              = ["databricks_ui_api"]
  }
  private_dns_zone_group {
    name                 = "service"
    private_dns_zone_ids = [var.private_dns_zone_id]
  }
}
