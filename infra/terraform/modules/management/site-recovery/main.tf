locals {
  inventory = {
    source     = var.source_vm.virtual_machine_id
    cache      = var.cache_storage_account_id
    automation = var.automation_account_id
  }
  networks = {
    source = var.source_vm.network_id
    target = var.target.network_id
    test   = var.target.test_network_id
  }
  dependency_ids = concat(values(local.inventory), values(local.networks), [var.source_vm.network_interface_id, var.target.resource_group_id], [for disk in var.managed_disks : disk.id], [for disk in var.managed_disks : disk.target_disk_encryption_set_id if disk.target_disk_encryption_set_id != null])
}

data "azurerm_recovery_services_vault" "existing" {
  name                = var.vault.name
  resource_group_name = var.vault.resource_group_name
}

# Metadata lookup avoids reading storage account keys into Terraform state.
data "azurerm_resources" "inventory" {
  for_each = local.inventory

  name                = try(split("/", each.value)[8], "invalid")
  resource_group_name = try(split("/", each.value)[4], "invalid")
  type                = try(join("/", slice(split("/", each.value), 6, 8)), "invalid")
}

data "azurerm_resource_group" "target" {
  name = try(split("/", var.target.resource_group_id)[4], "invalid")
}

data "azurerm_virtual_network" "existing" {
  for_each = local.networks

  name                = try(split("/", each.value)[8], "invalid")
  resource_group_name = try(split("/", each.value)[4], "invalid")
}

data "azurerm_network_interface" "source" {
  name                = try(split("/", var.source_vm.network_interface_id)[8], "invalid")
  resource_group_name = try(split("/", var.source_vm.network_interface_id)[4], "invalid")
}

data "azurerm_managed_disk" "source" {
  for_each = var.managed_disks

  name                = try(split("/", each.value.id)[8], "invalid")
  resource_group_name = try(split("/", each.value.id)[4], "invalid")
}

# ASR-STD-001 and ASR-STD-005: same-region dependencies and explicit zonal placement.
resource "azurerm_site_recovery_fabric" "this" {
  name                = "${var.name}-fabric"
  resource_group_name = var.vault.resource_group_name
  recovery_vault_name = data.azurerm_recovery_services_vault.existing.name
  location            = var.location

  lifecycle {
    precondition {
      condition = (
        lower(data.azurerm_recovery_services_vault.existing.location) == var.location &&
        lower(data.azurerm_resource_group.target.location) == var.location &&
        lower(data.azurerm_resource_group.target.id) == lower(var.target.resource_group_id) &&
        alltrue([for id in local.dependency_ids : try(lower(split("/", id)[2]) == lower(split("/", data.azurerm_recovery_services_vault.existing.id)[2]), false)]) &&
        alltrue([for key, result in data.azurerm_resources.inventory : length(result.resources) == 1 && alltrue([
          for item in result.resources : lower(item.id) == lower(local.inventory[key]) && lower(item.location) == var.location
        ])]) &&
        alltrue([for key, network in data.azurerm_virtual_network.existing : lower(network.id) == lower(local.networks[key]) && lower(network.location) == var.location])
      )
      error_message = "Every dependency must resolve to the exact requested resource in one subscription and region."
    }
    precondition {
      condition = (
        contains(data.azurerm_virtual_network.existing["target"].subnets, var.target.subnet_name) &&
        contains(data.azurerm_virtual_network.existing["test"].subnets, var.target.test_subnet_name) &&
        lower(data.azurerm_network_interface.source.id) == lower(var.source_vm.network_interface_id) &&
        lower(data.azurerm_network_interface.source.location) == var.location &&
        lower(data.azurerm_network_interface.source.virtual_machine_id) == lower(var.source_vm.virtual_machine_id) &&
        length(data.azurerm_network_interface.source.ip_configuration) == 1 &&
        alltrue([for ip in data.azurerm_network_interface.source.ip_configuration : startswith(lower(ip.subnet_id), "${lower(var.source_vm.network_id)}/subnets/") && try(ip.public_ip_address_id == null || ip.public_ip_address_id == "", false)])
      )
      error_message = "Resolve existing target/test subnets and one private source NIC attached to the requested VM and source VNet. Network isolation still requires external verification."
    }
    precondition {
      condition = alltrue([for key, disk in data.azurerm_managed_disk.source :
        lower(disk.id) == lower(var.managed_disks[key].id) && lower(disk.location) == var.location &&
        contains(["Standard_LRS", "StandardSSD_LRS", "Premium_LRS"], disk.storage_account_type) &&
        toset(disk.zones) == toset([var.source_vm.zone]) &&
        (try(disk.disk_encryption_set_id == null || disk.disk_encryption_set_id == "", false) || var.managed_disks[key].target_disk_encryption_set_id != null)
      ])
      error_message = "Source disks must be supported LRS disks in the source zone and region. CMK source disks require an explicit target encryption set. Verify the complete attachment inventory externally."
    }
  }
}

resource "azurerm_site_recovery_protection_container" "source" {
  name                 = "${var.name}-source"
  resource_group_name  = var.vault.resource_group_name
  recovery_vault_name  = data.azurerm_recovery_services_vault.existing.name
  recovery_fabric_name = azurerm_site_recovery_fabric.this.name
}

resource "azurerm_site_recovery_protection_container" "target" {
  name                 = "${var.name}-target"
  resource_group_name  = var.vault.resource_group_name
  recovery_vault_name  = data.azurerm_recovery_services_vault.existing.name
  recovery_fabric_name = azurerm_site_recovery_fabric.this.name
}

# ASR-STD-008: settings express the selected policy, not measured recovery objectives.
resource "azurerm_site_recovery_replication_policy" "this" {
  name                                                 = "${var.name}-policy"
  resource_group_name                                  = var.vault.resource_group_name
  recovery_vault_name                                  = data.azurerm_recovery_services_vault.existing.name
  recovery_point_retention_in_minutes                  = var.policy.recovery_point_retention_minutes
  application_consistent_snapshot_frequency_in_minutes = var.policy.application_consistent_snapshot_frequency_minutes

  depends_on = [azurerm_site_recovery_fabric.this]

  lifecycle {
    prevent_destroy = true
  }
}

# ASR-STD-014: use an existing authorised system-assigned update identity.
resource "azurerm_site_recovery_protection_container_mapping" "this" {
  name                                      = "${var.name}-mapping"
  resource_group_name                       = var.vault.resource_group_name
  recovery_vault_name                       = data.azurerm_recovery_services_vault.existing.name
  recovery_fabric_name                      = azurerm_site_recovery_fabric.this.name
  recovery_source_protection_container_name = azurerm_site_recovery_protection_container.source.name
  recovery_target_protection_container_id   = azurerm_site_recovery_protection_container.target.id
  recovery_replication_policy_id            = azurerm_site_recovery_replication_policy.this.id

  automatic_update {
    enabled               = true
    automation_account_id = var.automation_account_id
    authentication_type   = "SystemAssignedIdentity"
  }
}

# One regional fabric serves both zones, matching the provider's same-region fixture.
# ASR-STD-002: keep test placement explicit and separate from actual failover placement.
resource "azurerm_site_recovery_replicated_vm" "this" {
  name                                      = var.name
  resource_group_name                       = var.vault.resource_group_name
  recovery_vault_name                       = data.azurerm_recovery_services_vault.existing.name
  source_recovery_fabric_name               = azurerm_site_recovery_fabric.this.name
  source_vm_id                              = var.source_vm.virtual_machine_id
  recovery_replication_policy_id            = azurerm_site_recovery_replication_policy.this.id
  source_recovery_protection_container_name = azurerm_site_recovery_protection_container.source.name
  target_recovery_fabric_id                 = azurerm_site_recovery_fabric.this.id
  target_recovery_protection_container_id   = azurerm_site_recovery_protection_container.target.id
  target_resource_group_id                  = var.target.resource_group_id
  target_zone                               = var.target.zone
  target_network_id                         = var.target.network_id
  test_network_id                           = var.target.test_network_id
  target_virtual_machine_size               = var.target.virtual_machine_size

  dynamic "managed_disk" {
    for_each = var.managed_disks
    content {
      disk_id                       = managed_disk.value.id
      staging_storage_account_id    = var.cache_storage_account_id
      target_resource_group_id      = var.target.resource_group_id
      target_disk_type              = managed_disk.value.target_disk_type
      target_replica_disk_type      = managed_disk.value.target_replica_disk_type
      target_disk_encryption_set_id = managed_disk.value.target_disk_encryption_set_id
    }
  }

  network_interface {
    source_network_interface_id = var.source_vm.network_interface_id
    target_subnet_name          = var.target.subnet_name
    failover_test_subnet_name   = var.target.test_subnet_name
  }

  timeouts {
    create = "6h"
  }

  depends_on = [azurerm_site_recovery_protection_container_mapping.this]

  lifecycle {
    prevent_destroy = true
  }
}
