variable "name" {
  description = "Identity name. Cannot change after creation. Azure allows 3 to 128 letters, numbers, hyphens and underscores, starting with a letter or number. WARNING: an identity assigned to a virtual machine or scale set is limited to 24 characters, and this module does not check that, because it cannot see the host. Shorten the name for those hosts."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[a-zA-Z0-9][a-zA-Z0-9_-]{2,127}$", var.name))
    error_message = "MI-STD-017: use 3 to 128 letters, numbers, hyphens and underscores, starting with a letter or number."
  }
}

variable "resource_group_name" {
  description = "Name of an existing resource group. Azure cannot move an identity to another group."
  type        = string
  nullable    = false
}

variable "location" {
  description = "Azure region. An input from the adopting organisation, with no default. Changing it replaces the identity."
  type        = string
  nullable    = false
}

variable "tags" {
  description = "Tags for the identity. Must hold non-blank cost_centre, owner, environment and data_classification (GR-003, MI-STD-019)."
  type        = map(string)
  nullable    = false
  validation {
    condition = alltrue([
      for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(length(trimspace(var.tags[key])) > 0, false)
    ])
    error_message = "GR-003 and MI-STD-019 require nonblank cost_centre, owner, environment and data_classification tags."
  }
}

variable "lock" {
  description = "Resource lock on the identity (MI-STD-014). The default asks for a CanNotDelete lock. Set null only for a throwaway test identity; a lock blocks an ordinary delete, so remove it through a reviewed plan before you delete the identity."
  type = object({
    kind = optional(string, "CanNotDelete")
    name = optional(string)
  })
  default = {}
  validation {
    condition     = var.lock == null ? true : var.lock.kind == "CanNotDelete"
    error_message = "Only CanNotDelete is supported. ReadOnly would also block changes to the identity's tags and federated credentials."
  }
}

variable "federated_credentials" {
  description = "Federated identity credentials (MI-STD-005, MI-STD-006), in the order they are created. Each has a name of 3 to 120 characters that cannot change, an issuer and an exact subject. The audience is fixed to api://AzureADTokenExchange. Empty creates none. At most 20 for each identity. Changing an issuer or subject, or removing a credential, stops the workload that used it from signing in as the identity. Credentials are keyed to list position, so removing or reordering one replaces every credential after it, and the workloads on them cannot sign in meanwhile. Append new credentials only. Remove from the end."
  type = list(object({
    name    = string
    issuer  = string
    subject = string
  }))
  default  = []
  nullable = false
  validation {
    condition     = length(var.federated_credentials) <= 20
    error_message = "MI-STD-005: an identity holds at most 20 federated credentials."
  }
  validation {
    condition     = alltrue([for c in var.federated_credentials : length(c.name) >= 3 && length(c.name) <= 120])
    error_message = "MI-STD-005: a credential name is 3 to 120 characters and cannot change."
  }
  validation {
    condition     = length(distinct([for c in var.federated_credentials : c.name])) == length(var.federated_credentials)
    error_message = "MI-STD-005: each credential needs its own name."
  }
  validation {
    condition     = length(distinct([for c in var.federated_credentials : "${c.issuer} ${c.subject}"])) == length(var.federated_credentials)
    error_message = "MI-STD-005: an issuer and subject pair is unique for each identity."
  }
  validation {
    condition = alltrue([
      for c in var.federated_credentials :
      length(trimspace(c.issuer)) > 0 && length(c.issuer) <= 600 && length(trimspace(c.subject)) > 0 && length(c.subject) <= 600
    ])
    error_message = "MI-STD-005: the issuer and the subject must not be blank and are each at most 600 characters."
  }
  validation {
    condition     = alltrue([for c in var.federated_credentials : !strcontains(c.subject, "*")])
    error_message = "MI-STD-006: a subject must name one workload. Wildcards are not allowed."
  }
}
