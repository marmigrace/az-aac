resource "azurerm_network_ddos_protection_plan" "this" {
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
}

resource "azurerm_monitor_metric_alert" "attack" {
  for_each            = var.public_ip_ids
  name                = "${var.name}-attack-${each.key}"
  resource_group_name = var.resource_group_name
  scopes              = [each.value]
  severity            = 1
  enabled             = true
  frequency           = "PT1M"
  window_size         = "PT5M"
  tags                = var.tags

  criteria {
    metric_namespace = "Microsoft.Network/publicIPAddresses"
    metric_name      = "IfUnderDDoSAttack"
    aggregation      = "Maximum"
    operator         = "GreaterThanOrEqual"
    threshold        = 1
  }

  action {
    action_group_id = var.action_group_id
  }
}
