mock_provider "azurerm" {}

variables {
  name                = "egns-example-test-aue-001"
  resource_group_name = "rg-example-test-aue-001"
  location            = "australiaeast"
  topic_name          = "orders-example"
  capacity            = 1
  retention_days      = 7
  tags = {
    cost_centre         = "example"
    owner               = "platform"
    environment         = "test"
    data_classification = "public"
  }
}

run "EG_STD_004_private_namespace" {
  command = plan
  assert {
    condition     = azurerm_eventgrid_namespace.this.public_network_access == "Disabled"
    error_message = "Disable public access on the namespace."
  }
}

run "EG_STD_018_cost_tags" {
  command = plan
  assert {
    condition     = azurerm_eventgrid_namespace.this.tags == var.tags
    error_message = "Tag the namespace at creation."
  }
}

run "standard_system_identity" {
  command = plan
  assert {
    condition     = azurerm_eventgrid_namespace.this.sku == "Standard" && azurerm_eventgrid_namespace.this.identity[0].type == "SystemAssigned" && azurerm_eventgrid_namespace.this.capacity == 1
    error_message = "Plan one Standard throughput unit with an account identity."
  }
}

run "topic_retention" {
  command = plan
  assert {
    condition     = azurerm_eventgrid_namespace_topic.events.event_retention_in_days == 7 && azurerm_eventgrid_namespace_topic.events.name == "orders-example"
    error_message = "Plan the selected topic and retention."
  }
}

run "reject_invalid_name" {
  command = plan
  variables {
    name = "x"
  }
  expect_failures = [var.name]
}

run "reject_invalid_resource_group_name" {
  command = plan
  variables {
    resource_group_name = "group."
  }
  expect_failures = [var.resource_group_name]
}

run "reject_invalid_location" {
  command = plan
  variables {
    location = "two words"
  }
  expect_failures = [var.location]
}

run "reject_invalid_topic_name" {
  command = plan
  variables {
    topic_name = "two words"
  }
  expect_failures = [var.topic_name]
}

run "reject_invalid_capacity" {
  command = plan
  variables {
    capacity = 41
  }
  expect_failures = [var.capacity]
}

run "reject_invalid_retention_days" {
  command = plan
  variables {
    retention_days = 8
  }
  expect_failures = [var.retention_days]
}

run "reject_invalid_tags" {
  command = plan
  variables {
    tags = {
      cost_centre         = "example"
      owner               = " "
      environment         = "test"
      data_classification = "public"
    }
  }
  expect_failures = [var.tags]
}

run "reject_missing_cost_tag" {
  command = plan
  variables {
    tags = {
      owner               = "platform"
      environment         = "test"
      data_classification = "public"
    }
  }
  expect_failures = [var.tags]
}

run "reject_duplicate_owner_tag" {
  command = plan
  variables {
    tags = {
      cost_centre         = "example"
      owner               = "platform"
      environment         = "test"
      data_classification = "public"
      OWNER               = "another-team"
    }
  }
  expect_failures = [var.tags]
}

run "reject_invalid_tag_key" {
  command = plan
  variables {
    tags = {
      cost_centre         = "example"
      owner               = "platform"
      environment         = "test"
      data_classification = "public"
      "team/name"         = "network"
    }
  }
  expect_failures = [var.tags]
}

run "reject_zero_capacity" {
  command = plan
  variables {
    capacity = 0
  }
  expect_failures = [var.capacity]
}

run "reject_fractional_units" {
  command = plan
  variables {
    capacity = 2.5
  }
  expect_failures = [var.capacity]
}

run "reject_zero_days" {
  command = plan
  variables {
    retention_days = 0
  }
  expect_failures = [var.retention_days]
}

run "capacity_ceiling" {
  command = plan
  variables {
    capacity = 40
  }
  assert {
    condition     = azurerm_eventgrid_namespace.this.capacity == 40
    error_message = "Keep the approved boundary in the proposed configuration."
  }
}

run "one_day_retention" {
  command = plan
  variables {
    retention_days = 1
  }
  assert {
    condition     = azurerm_eventgrid_namespace_topic.events.event_retention_in_days == 1
    error_message = "Keep the approved boundary in the proposed configuration."
  }
}
