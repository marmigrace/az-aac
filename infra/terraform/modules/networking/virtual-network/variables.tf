variable "name" {
  type     = string
  nullable = false
  validation {
    condition     = can(regex("^[A-Za-z0-9][A-Za-z0-9_.-]{0,62}[A-Za-z0-9_]$", var.name))
    error_message = "VNet name must be 2–64 characters, start with an alphanumeric and end with an alphanumeric or underscore; only alphanumerics, underscores, periods and hyphens are allowed."
  }
}

variable "resource_group_name" {
  type     = string
  nullable = false
  validation {
    condition     = length(trimspace(var.resource_group_name)) > 0 && var.resource_group_name == trimspace(var.resource_group_name)
    error_message = "Provide an existing resource group name without surrounding whitespace."
  }
}

variable "location" {
  type     = string
  nullable = false
  validation {
    condition     = length(trimspace(var.location)) > 0 && var.location == trimspace(var.location)
    error_message = "Provide a region without surrounding whitespace."
  }
}

variable "address_space" {
  type     = list(string)
  nullable = false
  validation {
    condition = length(var.address_space) > 0 && alltrue([
      for prefix in var.address_space : try(
        can(cidrnetmask(prefix)) &&
        prefix == "${cidrhost(prefix, 0)}/${tonumber(split("/", prefix)[1])}",
        false
      )
    ])
    error_message = "Provide at least one canonical IPv4 CIDR prefix, without host bits."
  }
  validation {
    condition = try(alltrue(flatten([
      for i, a in var.address_space : [
        for j, b in var.address_space : i == j || (
          cidrsubnet("${cidrhost(a, 0)}/${min(tonumber(split("/", a)[1]), tonumber(split("/", b)[1]))}", 0, 0) !=
          cidrsubnet("${cidrhost(b, 0)}/${min(tonumber(split("/", a)[1]), tonumber(split("/", b)[1]))}", 0, 0)
        )
      ]
    ])), false)
    error_message = "Address prefixes must be valid and must not overlap or repeat."
  }
}

variable "tags" {
  type     = map(string)
  nullable = false
  validation {
    condition = alltrue([
      for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(length(trimspace(var.tags[key])) > 0, false)
    ])
    error_message = "GR-003 requires nonblank cost_centre, owner, environment and data_classification tags."
  }
}
