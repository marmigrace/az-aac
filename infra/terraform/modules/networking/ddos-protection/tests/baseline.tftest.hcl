# Synthetic values for mock plans only.
mock_provider "azurerm" {
  override_during = plan
}
variables {
  name                = "ddos-protection-test"
  resource_group_name = "rg-example-test-001"
  location            = "examplelocation"
  tags                = { owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" }
  action_group_id     = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Insights/actionGroups/ag-example"
  public_ip_ids       = { one = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/pip-example-a", two = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/pip-example-b" }
}

run "DDOS_STD_015_required_tags" {
  command = plan

  assert {
    condition     = azurerm_network_ddos_protection_plan.this.tags == var.tags && alltrue([for a in azurerm_monitor_metric_alert.attack : a.tags == var.tags])
    error_message = "Apply the supplied tags to every resource that supports them."
  }
}

run "DDOS_STD_009_attack_alert" {
  command = plan

  assert {
    condition     = length(azurerm_monitor_metric_alert.attack) == 2 && alltrue([for k, a in azurerm_monitor_metric_alert.attack : a.enabled && one(a.scopes) == var.public_ip_ids[k] && one(a.action).action_group_id == var.action_group_id && a.criteria[0].metric_namespace == "Microsoft.Network/publicIPAddresses" && a.criteria[0].metric_name == "IfUnderDDoSAttack" && a.criteria[0].aggregation == "Maximum" && a.criteria[0].threshold == 1 && a.criteria[0].operator == "GreaterThanOrEqual"])
    error_message = "Check each approved address has a correctly routed attack alert."
  }
}

run "single_address" {
  command = plan
  variables { public_ip_ids = { one = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/pip-example-a" } }
  assert {
    condition     = length(azurerm_monitor_metric_alert.attack) == 1 && azurerm_monitor_metric_alert.attack["one"].frequency == "PT1M" && azurerm_monitor_metric_alert.attack["one"].window_size == "PT5M" && azurerm_monitor_metric_alert.attack["one"].severity == 1
    error_message = "Allow one approved address and keep the response window."
  }
}

run "reject_missing_tags" {
  command = plan
  variables { tags = { owner = "test" } }
  expect_failures = [var.tags]
}

run "reject_blank_owner" {
  command = plan
  variables { tags = { owner = " ", cost_centre = "shared", environment = "test", data_classification = "internal" } }
  expect_failures = [var.tags]
}

run "reject_duplicate_tag_case" {
  command = plan
  variables { tags = { OWNER = "other", owner = "platform", cost_centre = "shared", environment = "test", data_classification = "internal" } }
  expect_failures = [var.tags]
}

run "reject_invalid_name" {
  command = plan
  variables { name = "x" }
  expect_failures = [var.name]
}

run "reject_group_path" {
  command = plan
  variables { resource_group_name = "bad/group" }
  expect_failures = [var.resource_group_name]
}

run "reject_empty_location" {
  command = plan
  variables { location = " " }
  expect_failures = [var.location]
}

run "reject_empty" {
  command = plan
  variables { public_ip_ids = {} }
  expect_failures = [var.public_ip_ids]
}

run "reject_duplicates" {
  command = plan
  variables { public_ip_ids = { one = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/pip-example-a", two = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/PIP-example-a" } }
  expect_failures = [var.public_ip_ids]
}

run "reject_network" {
  command = plan
  variables { public_ip_ids = { one = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/virtualNetworks/vnet-example-test-001" } }
  expect_failures = [var.public_ip_ids]
}

run "reject_other_scope" {
  command = plan
  variables { public_ip_ids = { one = "/subscriptions/00000000-0000-0000-0000-000000000008/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/pip-example-a" } }
  expect_failures = [var.public_ip_ids]
}

run "reject_invalid_label" {
  command = plan
  variables { public_ip_ids = { "a/name" = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-example-test-001/providers/Microsoft.Network/publicIPAddresses/pip-example-b" } }
  expect_failures = [var.public_ip_ids]
}
