mock_provider "azurerm" {
}

variables {
  subscription_id       = "00000000-0000-0000-0000-000000000000"
  name                  = "dataexample"
  resource_group_name   = "rg-example"
  location              = "example"
  tags                  = { cost_centre = "research", environment = "test", owner = "data", data_classification = "internal" }
  subnet_id             = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example/providers/Microsoft.Network/virtualNetworks/vnet-example/subnets/snet-example"
  zone                  = "2"
  maintenance_start_utc = "22:00"
}

run "inspect_service_contract" {
  command = plan
  assert {
    condition     = output.sku == "AMLFS-Durable-Premium-250" && output.capacity_tib == 8
    error_message = "The example must return the selected service profile."
  }
}

run "refuse_invalid_subscription" {
  command = plan
  variables { subscription_id = "invalid" }
  expect_failures = [var.subscription_id]
}

run "refuse_cross_subscription_attachment" {
  command = plan
  variables { subscription_id = "00000000-0000-0000-0000-000000000009" }
  expect_failures = [var.subscription_id]
}
