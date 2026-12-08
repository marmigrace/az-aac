terraform {
  required_version = ">= 1.9, < 2.0"
  required_providers {
    azapi = {
      source  = "Azure/azapi"
      version = "~> 2.12"
    }
  }
}

locals {
  api_server_access_profile = {
    enable_private_cluster             = true
    enable_private_cluster_public_fqdn = false
    disable_run_command                = true
  }

  aad_profile = {
    managed                = true
    enable_azure_rbac      = true
    admin_group_object_ids = var.admin_group_object_ids
  }

  network_profile = {
    network_plugin      = "azure"
    network_plugin_mode = "overlay"
    network_dataplane   = "cilium"
    network_policy      = "cilium"
    outbound_type       = var.outbound_type
  }

  auto_upgrade_profile = {
    upgrade_channel         = "stable"
    node_os_upgrade_channel = "NodeImage"
  }

  pool_defaults = {
    enable_auto_scaling   = true
    enable_node_public_ip = false
    os_sku                = "Ubuntu"
    vnet_subnet_id        = var.node_subnet_id
    availability_zones    = var.availability_zones
    tags                  = var.tags
  }

  system_pool = merge(local.pool_defaults, {
    name        = "system"
    mode        = "System"
    vm_size     = var.system_node_pool.vm_size
    min_count   = var.system_node_pool.min_count
    max_count   = var.system_node_pool.max_count
    count_of    = var.system_node_pool.min_count
    node_taints = tolist(["CriticalAddonsOnly=true:NoSchedule"])
  })

  user_pool = merge(local.pool_defaults, {
    name      = "user"
    mode      = "User"
    vm_size   = var.user_node_pool.vm_size
    min_count = var.user_node_pool.min_count
    max_count = var.user_node_pool.max_count
    count_of  = var.user_node_pool.min_count
  })
}

module "cluster" {
  source  = "Azure/avm-res-containerservice-managedcluster/azurerm"
  version = "0.9.0"

  name      = var.name
  parent_id = var.parent_id
  location  = var.location
  tags      = var.tags

  sku = {
    name = "Base"
    tier = var.sku_tier
  }

  managed_identities = {
    user_assigned_resource_ids = [var.identity_id]
  }

  api_server_access_profile = local.api_server_access_profile
  aad_profile               = local.aad_profile
  disable_local_accounts    = true
  enable_rbac               = true
  oidc_issuer_profile       = { enabled = true }
  security_profile = {
    workload_identity = { enabled = true }
    image_cleaner     = { enabled = true, interval_hours = 168 }
    defender = var.defender_workspace_id == null ? null : {
      log_analytics_workspace_resource_id = var.defender_workspace_id
      security_monitoring                 = { enabled = true }
    }
  }

  network_profile    = local.network_profile
  default_agent_pool = local.system_pool
  agent_pools        = { user = local.user_pool }

  auto_upgrade_profile = local.auto_upgrade_profile

  addon_profile_azure_policy = { enabled = true }
  addon_profile_key_vault_secrets_provider = {
    enabled = true
    config  = { enable_secret_rotation = true }
  }

  diagnostic_settings = var.diagnostic_settings
  lock                = var.lock
  enable_telemetry    = var.enable_telemetry
}
