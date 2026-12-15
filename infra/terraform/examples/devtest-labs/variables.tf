variable "subscription_id" {
  description = "Deployment subscription UUID."
  type        = string
  nullable    = false

  validation {
    condition     = can(regex("^[[:xdigit:]]{8}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{4}-[[:xdigit:]]{12}$", var.subscription_id))
    error_message = "Use a valid subscription UUID."
  }
}

variable "name" {
  description = "Lab name using the profile naming rule of 3 to 32 lowercase letters, digits or internal hyphens."
  type        = string
  nullable    = false
}

variable "resource_group_name" {
  description = "Name of the existing resource group."
  type        = string
  nullable    = false
}

variable "location" {
  description = "Approved lower-case region code without spaces."
  type        = string
  nullable    = false
}

variable "shutdown_utc" {
  description = "24-hour UTC time as HHMM, from 0000 to 2359."
  type        = string
  nullable    = false
}

variable "tags" {
  description = "Approved non-blank tags including owner, cost_centre, environment and data_classification."
  type        = map(string)
  nullable    = false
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
}
