mock_provider "azurerm" {
  override_during = plan
  mock_resource "azurerm_databricks_workspace" {
    defaults = { id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Databricks/workspaces/dataexample" }
  }
}

variables {
  name                       = "dataexample"
  resource_group_name        = "rg-example"
  location                   = "example"
  tags                       = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  virtual_network_id         = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example"
  host_subnet_name           = "snet-host"
  container_subnet_name      = "snet-container"
  access_connector_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Databricks/accessConnectors/connector-example"
  private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  private_dns_zone_id        = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/privatelink.azuredatabricks.net"
}

run "DBX_STD_001_private_api" {
  command = plan
  assert {
    condition     = !azurerm_databricks_workspace.this.public_network_access_enabled && azurerm_private_endpoint.service.private_service_connection[0].private_connection_resource_id == azurerm_databricks_workspace.this.id && one(azurerm_private_endpoint.service.private_service_connection[0].subresource_names) == "databricks_ui_api" && one(azurerm_private_endpoint.service.private_dns_zone_group[0].private_dns_zone_ids) == var.private_dns_zone_id
    error_message = "Disable public workspace access and associate the private API endpoint and DNS zone."
  }
}

run "private_compute" {
  command = plan
  assert {
    condition     = azurerm_databricks_workspace.this.sku == "premium" && azurerm_databricks_workspace.this.custom_parameters[0].no_public_ip && azurerm_databricks_workspace.this.network_security_group_rules_required == "NoAzureDatabricksRules" && azurerm_databricks_workspace.this.custom_parameters[0].virtual_network_id == var.virtual_network_id && azurerm_databricks_workspace.this.custom_parameters[0].public_subnet_name == var.host_subnet_name && azurerm_databricks_workspace.this.custom_parameters[0].private_subnet_name == var.container_subnet_name
    error_message = "Use two dedicated subnets with secure cluster connectivity."
  }
}

run "storage_boundary" {
  command = plan
  assert {
    condition     = azurerm_databricks_workspace.this.access_connector_id == var.access_connector_id && azurerm_databricks_workspace.this.default_storage_firewall_enabled && azurerm_databricks_workspace.this.infrastructure_encryption_enabled && azurerm_databricks_workspace.this.custom_parameters[0].storage_account_sku_name == "Standard_ZRS"
    error_message = "Protect default storage using the selected connector, firewall and encryption."
  }
}

run "workspace_tags" {
  command = plan
  assert {
    condition     = azurerm_databricks_workspace.this.tags == var.tags && azurerm_private_endpoint.service.tags == var.tags
    error_message = "Tag the workspace and API endpoint."
  }
}

run "refuse_duplicate_tag_key" {
  command = plan
  variables { tags = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal", OWNER = "other" } }
  expect_failures = [var.tags]
}

run "refuse_host_subnet_for_endpoint" {
  command = plan
  variables { private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-host" }
  expect_failures = [var.private_endpoint_subnet_id]
}

run "refuse_name" {
  command = plan
  variables { name = "invalid name" }
  expect_failures = [var.name]
}

run "refuse_tags" {
  command = plan
  variables { tags = { cost_centre = "research", environment = "test", owner = "data", data_classification = " " } }
  expect_failures = [var.tags]
}

run "refuse_virtual_network_id" {
  command = plan
  variables { virtual_network_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/wrong" }
  expect_failures = [var.virtual_network_id]
}

run "refuse_host_subnet_name" {
  command = plan
  variables { host_subnet_name = "invalid name" }
  expect_failures = [var.host_subnet_name]
}

run "refuse_container_subnet_name" {
  command = plan
  variables { container_subnet_name = "SNET-HOST" }
  expect_failures = [var.container_subnet_name]
}

run "refuse_access_connector_id" {
  command = plan
  variables { access_connector_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/wrong" }
  expect_failures = [var.access_connector_id]
}

run "refuse_private_endpoint_subnet_id" {
  command = plan
  variables { private_endpoint_subnet_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Storage/storageAccounts/wrong" }
  expect_failures = [var.private_endpoint_subnet_id]
}

run "refuse_private_dns_zone_id" {
  command = plan
  variables { private_dns_zone_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/privateDnsZones/example.org" }
  expect_failures = [var.private_dns_zone_id]
}
