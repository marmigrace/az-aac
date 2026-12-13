variable "automation_account_id" {
  type        = string
  description = "Existing Automation account with system-assigned identity and authorised Mobility service update permissions."
  nullable    = false
  validation {
    condition     = try((can(regex("(?i)^/subscriptions/[^/]+/resourceGroups/[^/]+/providers/Microsoft.Automation/automationAccounts/[^/]+$", var.automation_account_id))), false)
    error_message = "Supply an Automation account resource ID."
  }
}

variable "cache_storage_account_id" {
  type        = string
  description = "Existing dedicated cache. The readiness review must verify redundancy, soft-delete exclusions, encryption, identity and network compatibility."
  nullable    = false
  validation {
    condition     = try((can(regex("(?i)^/subscriptions/[^/]+/resourceGroups/[^/]+/providers/Microsoft.Storage/storageAccounts/[a-z0-9]{3,24}$", var.cache_storage_account_id))), false)
    error_message = "Supply a storage account resource ID."
  }
}

variable "location" {
  type        = string
  description = "One approved Azure region in canonical form, for example australiaeast. Verify current zone-to-zone support before use."
  nullable    = false
  validation {
    condition     = try((can(regex("^[a-z][a-z0-9]+$", var.location))), false)
    error_message = "Use a canonical Azure location without spaces."
  }
}

variable "managed_disks" {
  type = map(object({
    id                            = string
    target_disk_type              = string
    target_replica_disk_type      = string
    target_disk_encryption_set_id = optional(string)
  }))
  description = "Every attached managed disk, including the OS disk. This profile supports LRS Standard, Standard SSD and Premium SSD disks only."
  nullable    = false
  validation {
    condition = try((length(var.managed_disks) > 0 && length(distinct([for disk in var.managed_disks : lower(disk.id)])) == length(var.managed_disks) && alltrue([
      for disk in var.managed_disks :
      can(regex("(?i)^/subscriptions/[^/]+/resourceGroups/[^/]+/providers/Microsoft.Compute/disks/[^/]+$", disk.id)) &&
      contains(["Standard_LRS", "StandardSSD_LRS", "Premium_LRS"], disk.target_disk_type) &&
      contains(["Standard_LRS", "StandardSSD_LRS", "Premium_LRS"], disk.target_replica_disk_type) &&
      (disk.target_disk_encryption_set_id == null || can(regex("(?i)^/subscriptions/[^/]+/resourceGroups/[^/]+/providers/Microsoft.Compute/diskEncryptionSets/[^/]+$", disk.target_disk_encryption_set_id)))
    ])), false)
    error_message = "Supply unique managed disk IDs and supported LRS target types. Encryption set IDs must identify disk encryption sets."
  }
}

variable "name" {
  type        = string
  description = "Prefix for dedicated Site Recovery objects in the existing vault."
  nullable    = false
  validation {
    condition     = try((can(regex("^[a-zA-Z][a-zA-Z0-9-]{2,39}$", var.name))), false)
    error_message = "Use 3 to 40 letters, digits or hyphens, starting with a letter."
  }
}

variable "policy" {
  type = object({
    recovery_point_retention_minutes                  = number
    application_consistent_snapshot_frequency_minutes = number
  })
  description = "Adopter-approved retention and application-consistent snapshot interval. Neither setting guarantees an RPO."
  nullable    = false
  validation {
    condition = try(((
      var.policy.recovery_point_retention_minutes >= 60 && var.policy.recovery_point_retention_minutes <= 4320 &&
      floor(var.policy.recovery_point_retention_minutes) == var.policy.recovery_point_retention_minutes &&
      var.policy.application_consistent_snapshot_frequency_minutes >= 60 &&
      floor(var.policy.application_consistent_snapshot_frequency_minutes) == var.policy.application_consistent_snapshot_frequency_minutes &&
      var.policy.application_consistent_snapshot_frequency_minutes <= var.policy.recovery_point_retention_minutes
    )), false)
    error_message = "Use whole minutes, retention from 60 to 4320 and snapshot frequency from 60 up to retention. These are profile limits."
  }
}

variable "readiness" {
  type = object({
    support_review_reference     = string
    cache_review_reference       = string
    network_review_reference     = string
    encryption_review_reference  = string
    independent_backup_reference = string
    recovery_authority_reference = string
  })
  description = "References to completed adopter reviews. No defaults. These are declarations, not evidence verified by Terraform. Unresolved exceptions must not be approved."
  nullable    = false
  validation {
    condition     = try((alltrue([for reference in values(var.readiness) : try(length(trimspace(reference)) >= 8, false)])), false)
    error_message = "Supply a non-empty review reference of at least eight characters for every prerequisite. Resolve cache/network exceptions before approval."
  }
}

variable "source_vm" {
  type = object({
    virtual_machine_id   = string
    zone                 = string
    network_interface_id = string
    network_id           = string
  })
  description = "Existing standalone zonal VM, one NIC and one IP configuration. The support review verifies VM zone, OS, complete disk inventory and source features."
  nullable    = false
  validation {
    condition = try(((
      can(regex("(?i)^/subscriptions/[^/]+/resourceGroups/[^/]+/providers/Microsoft.Compute/virtualMachines/[^/]+$", var.source_vm.virtual_machine_id)) &&
      can(regex("(?i)^/subscriptions/[^/]+/resourceGroups/[^/]+/providers/Microsoft.Network/networkInterfaces/[^/]+$", var.source_vm.network_interface_id)) &&
      can(regex("(?i)^/subscriptions/[^/]+/resourceGroups/[^/]+/providers/Microsoft.Network/virtualNetworks/[^/]+$", var.source_vm.network_id)) &&
      contains(["1", "2", "3"], var.source_vm.zone)
    )), false)
    error_message = "Supply standalone VM, NIC and VNet IDs and source zone 1, 2 or 3."
  }
}

variable "target" {
  type = object({
    resource_group_id    = string
    zone                 = string
    network_id           = string
    subnet_name          = string
    test_network_id      = string
    test_subnet_name     = string
    virtual_machine_size = string
  })
  description = "Existing recovery resource group and regional networks. Test network must differ from both source and recovery networks. Subnets must already exist."
  nullable    = false
  validation {
    condition = try(((
      can(regex("(?i)^/subscriptions/[^/]+/resourceGroups/[^/]+$", var.target.resource_group_id)) &&
      alltrue([for id in [var.target.network_id, var.target.test_network_id] : can(regex("(?i)^/subscriptions/[^/]+/resourceGroups/[^/]+/providers/Microsoft.Network/virtualNetworks/[^/]+$", id))]) &&
      contains(["1", "2", "3"], var.target.zone) && var.target.zone != var.source_vm.zone &&
      lower(var.target.resource_group_id) != lower(join("/", slice(split("/", var.source_vm.virtual_machine_id), 0, 5))) &&
      !contains([lower(var.source_vm.network_id), lower(var.target.network_id)], lower(var.target.test_network_id)) &&
      alltrue([for name in [var.target.subnet_name, var.target.test_subnet_name, var.target.virtual_machine_size] : try(length(trimspace(name)) > 0, false)])
    )), false)
    error_message = "Choose a different recovery zone and resource group, a separate test network, existing subnets and an explicit recovery VM size."
  }
}

variable "vault" {
  type = object({
    name                = string
    resource_group_name = string
  })
  description = "Existing Recovery Services vault in the approved region. The adopter owns vault protection, access, private endpoints, DNS and diagnostics."
  nullable    = false
  validation {
    condition     = try((can(regex("^[a-zA-Z][a-zA-Z0-9-]{1,48}[a-zA-Z0-9]$", var.vault.name)) && can(regex("^[A-Za-z0-9_().-]{1,90}$", var.vault.resource_group_name)) && !endswith(var.vault.resource_group_name, ".")), false)
    error_message = "Supply a valid vault name and resource group name."
  }
}

variable "subscription_id" {
  type        = string
  description = "Subscription containing the existing recovery dependencies."
  nullable    = false
  validation {
    condition     = try((can(regex("^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$", var.subscription_id))), false)
    error_message = "Supply a subscription UUID."
  }
}
