variable "name" {
  description = "Lab name using the profile naming rule of 3 to 32 lowercase letters, digits or internal hyphens."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{1,30}[a-z0-9]$", var.name))
    error_message = "Check name against the input limits in the module README."
  }
}

variable "resource_group_name" {
  description = "Name of the existing resource group."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-zA-Z0-9_()-][a-zA-Z0-9_.()-]{0,88}[a-zA-Z0-9_()-]$", var.resource_group_name))
    error_message = "Check resource_group_name against the input limits in the module README."
  }
}

variable "location" {
  description = "Approved lower-case region code without spaces."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[a-z][a-z0-9]{2,29}$", var.location))
    error_message = "Check location against the input limits in the module README."
  }
}

variable "shutdown_utc" {
  description = "24-hour UTC time as HHMM, from 0000 to 2359."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^([01][0-9]|2[0-3])[0-5][0-9]$", var.shutdown_utc))
    error_message = "Check shutdown_utc against the input limits in the module README."
  }
}

variable "tags" {
  description = "Approved non-blank tags including owner, cost_centre, environment and data_classification."
  type        = map(string)
  nullable    = false

  validation {
    condition = length(var.tags) <= 50 && length(distinct([for k in keys(var.tags) : lower(k)])) == length(var.tags) && alltrue([for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(trimspace(var.tags[key]) != "", false)
      ]) && alltrue([for k, v in var.tags : try(
        trimspace(k) == k && length(k) > 0 && length(k) <= 512 && !can(regex("[<>%&?/:]", k)) &&
        trimspace(v) != "" && length(v) <= 256, false
    )])
    error_message = "Check tags against the input limits in the module README."
  }
}

variable "new_lab" {
  description = "Opt in only for a new disposable lab. Supply a reviewed Linux gallery image version, approved size and count, and a public SSH key."
  type = object({
    vm_name        = string
    vm_size        = string
    max_vms        = number
    admin_username = string
    ssh_public_key = string
    image = object({
      publisher = string
      offer     = string
      sku       = string
      version   = string
    })
  })
  default = null

  validation {
    condition = var.new_lab == null ? true : try(
      can(regex("^[a-z][a-z0-9-]{0,60}[a-z0-9]$", var.new_lab.vm_name)) &&
      can(regex("^Standard_[A-Za-z0-9_]+$", var.new_lab.vm_size)) &&
      var.new_lab.max_vms >= 1 && floor(var.new_lab.max_vms) == var.new_lab.max_vms &&
      can(regex("^[a-z][a-z0-9_]{1,30}$", var.new_lab.admin_username)) &&
      !contains(["root", "admin", "administrator", "user", "test"], lower(var.new_lab.admin_username)) &&
      can(regex("^ssh-rsa [A-Za-z0-9+/]{350,}={0,2}( [^\\r\\n]+)?$", var.new_lab.ssh_public_key)) &&
      alltrue([for value in values(var.new_lab.image) : can(regex("^[a-zA-Z0-9._-]+$", value))]) &&
    can(regex("^[0-9]+[.][0-9]+[.][0-9]+$", var.new_lab.image.version)), false)
    error_message = "Choose a named Linux VM, Standard size, positive whole VM limit, non-reserved username, RSA public key and a pinned numeric gallery image version."
  }
}
