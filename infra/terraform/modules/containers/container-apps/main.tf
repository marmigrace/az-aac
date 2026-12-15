# CONTAINERAPPS-STD-001, 002, 003 and 008. The environment has no public access.
resource "azurerm_container_app_environment" "this" {
  name                           = var.environment_name
  location                       = var.location
  resource_group_name            = var.resource_group_name
  infrastructure_subnet_id       = var.infrastructure_subnet_id
  internal_load_balancer_enabled = false
  public_network_access          = "Disabled"
  zone_redundancy_enabled        = true

  # AzureRM 4.81.0 sets both peer authentication and peer encryption here.
  # Read back both properties in Azure, as the provider reads only the first.
  mutual_tls_enabled = true
  logs_destination   = "azure-monitor"

  workload_profile {
    name                  = "Consumption"
    workload_profile_type = "Consumption"
  }

  tags = var.tags
}

# Leave log_analytics_destination_type unset. Azure does not keep Dedicated for the console and system categories,
# so setting it shows as drift on every plan.
resource "azurerm_monitor_diagnostic_setting" "this" {
  name                       = "diag-${var.environment_name}"
  target_resource_id         = azurerm_container_app_environment.this.id
  log_analytics_workspace_id = var.log_analytics_workspace_id

  enabled_log {
    category = "ContainerAppConsoleLogs"
  }

  enabled_log {
    category = "ContainerAppSystemLogs"
  }
}

resource "azurerm_container_app" "this" {
  name                         = var.app_name
  resource_group_name          = var.resource_group_name
  container_app_environment_id = azurerm_container_app_environment.this.id
  workload_profile_name        = "Consumption"
  revision_mode                = "Single"

  # CONTAINERAPPS-STD-005. The registry owner grants the pull role before rollout.
  identity {
    type         = "UserAssigned"
    identity_ids = [var.pull_identity_id]
  }

  registry {
    server   = var.registry_login_server
    identity = var.pull_identity_id
  }

  # External to the environment, via the private endpoint. The app authenticates callers.
  ingress {
    external_enabled           = true
    allow_insecure_connections = false
    target_port                = var.target_port
    transport                  = "http"

    traffic_weight {
      latest_revision = true
      percentage      = 100
    }
  }

  template {
    revision_suffix = var.revision_suffix
    min_replicas    = var.min_replicas
    max_replicas    = var.max_replicas

    http_scale_rule {
      name                = "requests"
      concurrent_requests = tostring(var.concurrent_requests)
    }

    container {
      name   = "app"
      image  = "${var.registry_login_server}/${var.image_repository}@${var.image_digest}"
      cpu    = 0.5
      memory = "1Gi"

      # CONTAINERAPPS-STD-011. Keep health traffic off the client listener.
      startup_probe {
        transport               = "HTTP"
        port                    = 8081
        path                    = "/startup"
        interval_seconds        = 5
        failure_count_threshold = 24
      }

      readiness_probe {
        transport = "HTTP"
        port      = 8081
        path      = "/ready"
      }

      liveness_probe {
        transport = "HTTP"
        port      = 8081
        path      = "/live"
      }
    }
  }

  tags = var.tags

  # Capture first-start logs. Client access still needs a DNS and routing test.
  depends_on = [azurerm_monitor_diagnostic_setting.this, azurerm_private_endpoint.this]
}
