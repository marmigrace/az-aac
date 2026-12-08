mock_provider "azurerm" {}

run "baseline" {
  command = plan
  variables {
    subscription_id     = "mock-subscription"
    name                = "exampleacr"
    resource_group_name = "example"
    location            = "australiaeast"
    tags = {
      cost_centre         = "shared"
      owner               = "platform"
      environment         = "test"
      data_classification = "internal"
    }
  }
  assert {
    condition     = module.registry.name == "exampleacr"
    error_message = "The example must pass the registry name through."
  }
}
