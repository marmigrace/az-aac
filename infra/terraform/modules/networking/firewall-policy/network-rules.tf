# NSI-STD-001/004. Each allow has one reviewed flow reference.
resource "azurerm_firewall_policy_rule_collection_group" "network" {
  count = length(var.network_rules) > 0 ? 1 : 0

  name               = "reviewed-network-flows"
  firewall_policy_id = azurerm_firewall_policy.this.id
  priority           = 100

  network_rule_collection {
    name     = "reviewed-network-flows"
    priority = 100
    action   = "Allow"

    dynamic "rule" {
      for_each = var.network_rules
      content {
        name                  = rule.key
        protocols             = [rule.value.protocol]
        source_addresses      = [rule.value.source_cidr]
        destination_addresses = [rule.value.destination_cidr]
        destination_ports     = [tostring(rule.value.destination_port)]
      }
    }
  }
}
