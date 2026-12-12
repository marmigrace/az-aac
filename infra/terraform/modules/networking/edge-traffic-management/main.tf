resource "azurerm_traffic_manager_profile" "this" {
  name                   = var.name
  resource_group_name    = var.resource_group_name
  traffic_routing_method = "Priority"
  profile_status         = "Enabled"

  dns_config {
    relative_name = var.name
    ttl           = 30
  }

  monitor_config {
    protocol                     = "HTTPS"
    port                         = 443
    path                         = var.probe_path
    expected_status_code_ranges  = ["200-200"]
    interval_in_seconds          = 30
    timeout_in_seconds           = 10
    tolerated_number_of_failures = 3
  }

  tags = var.tags
}

resource "azurerm_traffic_manager_external_endpoint" "this" {
  for_each = { primary = 1, secondary = 2 }

  name                 = each.key
  profile_id           = azurerm_traffic_manager_profile.this.id
  target               = var.endpoints[each.key]
  priority             = each.value
  enabled              = true
  always_serve_enabled = false
}
