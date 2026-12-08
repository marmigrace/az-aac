mock_provider "azurerm" {}

run "baseline" {
  command = plan
  variables {
    subscription_id     = "mock-subscription"
    name                = "crexampletestaustraliaeast001"
    resource_group_name = "rg-example-test-australiaeast-001"
    location            = "australiaeast"
    tags = {
      cost_centre         = "shared"
      owner               = "platform"
      environment         = "test"
      data_classification = "internal"
    }
  }
  assert {
    condition     = module.registry.name == "crexampletestaustraliaeast001"
    error_message = "The example must pass the registry name through."
  }
}
