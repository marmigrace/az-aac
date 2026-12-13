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
}

run "DTL_STD_011_daily_shutdown" {
  command = plan
  assert {
    condition     = azurerm_dev_test_schedule.this.task_type == "LabVmsShutdownTask" && azurerm_dev_test_schedule.this.name == "LabVmsShutdown" && azurerm_dev_test_schedule.this.status == "Enabled" && azurerm_dev_test_schedule.this.time_zone_id == "UTC" && azurerm_dev_test_schedule.this.daily_recurrence[0].time == "1900"
    error_message = "Enable the daily UTC stop for disposable virtual machines."
  }
}

run "no_webhook" {
  command = plan
  assert {
    condition     = azurerm_dev_test_schedule.this.notification_settings[0].status == "Disabled" && azurerm_dev_test_schedule.this.lab_name == "lab-example-test-aue-001"
    error_message = "Target the supplied lab without a webhook."
  }
}

run "approved_tags" {
  command = plan
  assert {
    condition     = azurerm_dev_test_schedule.this.tags == var.tags
    error_message = "Keep the approved tags on the planned resource."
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

run "reject_invalid_shutdown_utc" {
  command = plan
  variables {
    shutdown_utc = "2400"
  }
  expect_failures = [var.shutdown_utc]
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

run "reject_minutes_overflow" {
  command = plan
  variables {
    shutdown_utc = "2060"
  }
  expect_failures = [var.shutdown_utc]
}

run "midnight" {
  command = plan
  variables {
    shutdown_utc = "0000"
  }
  assert {
    condition     = azurerm_dev_test_schedule.this.daily_recurrence[0].time == "0000"
    error_message = "Keep the approved boundary in the proposed configuration."
  }
}

run "last_minute" {
  command = plan
  variables {
    shutdown_utc = "2359"
  }
  assert {
    condition     = azurerm_dev_test_schedule.this.daily_recurrence[0].time == "2359"
    error_message = "Keep the approved boundary in the proposed configuration."
  }
}
