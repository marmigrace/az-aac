variable "spokes" {
  description = "Exactly source and destination, each naming a new table, its existing resource group and the local subnet prefix."
  type = map(object({
    name                = string
    resource_group_name = string
    subnet_cidr         = string
  }))
  nullable = false
  validation {
    condition = try(
      toset(keys(var.spokes)) == toset(["source", "destination"]) &&
      lower(var.spokes.source.name) != lower(var.spokes.destination.name) &&
      alltrue([for s in values(var.spokes) :
        can(regex("^[A-Za-z0-9]([A-Za-z0-9_.-]{0,78}[A-Za-z0-9_])?$", s.name)) &&
        can(regex("^[A-Za-z0-9_().-]{1,90}$", s.resource_group_name)) && !endswith(s.resource_group_name, ".")
    ]), false)
    error_message = "Supply exactly source and destination with distinct table names and valid existing resource group names."
  }
  validation {
    condition = try(alltrue([for s in values(var.spokes) :
      can(cidrnetmask(s.subnet_cidr)) && can(regex("^((10[.]|172[.](1[6-9]|2[0-9]|3[01])[.]|192[.]168[.]).*/(1[6-9]|2[0-9])|(192[.]0[.]2|198[.]51[.]100|203[.]0[.]113)[.][0-9]+/2[4-9])$", s.subnet_cidr)) &&
      cidrhost(s.subnet_cidr, 0) == split("/", s.subnet_cidr)[0]
    ]), false)
    error_message = "Use canonical private IPv4 workload subnets (/16 to /29) or documentation subnets (/24 to /29)."
  }
  validation {
    condition = try(alltrue([for k, s in var.spokes :
      cidrhost("${cidrhost(var.spokes[k == "source" ? "destination" : "source"].subnet_cidr, 0)}/${split("/", s.subnet_cidr)[1]}", 0) != cidrhost(s.subnet_cidr, 0)
    ]), false)
    error_message = "The two workload subnet prefixes must not overlap or repeat."
  }
}

variable "next_hop_ip_address" {
  description = "Private appliance IPv4 address reachable directly from both workload subnets."
  type        = string
  nullable    = false
  validation {
    condition = try(
      cidrhost("${var.next_hop_ip_address}/32", 0) == var.next_hop_ip_address &&
      can(regex("^(10|172[.](1[6-9]|2[0-9]|3[01])|192[.]168|192[.]0[.]2|198[.]51[.]100|203[.]0[.]113)[.]", var.next_hop_ip_address)) &&
      alltrue([for s in values(var.spokes) :
        cidrhost("${var.next_hop_ip_address}/${split("/", s.subnet_cidr)[1]}", 0) != cidrhost(s.subnet_cidr, 0)
    ]), false)
    error_message = "Supply a private or documentation appliance IPv4 address outside both workload subnets."
  }
}

variable "location" {
  description = "Owner-selected Azure region."
  type        = string
  nullable    = false
  validation {
    condition     = length(trimspace(var.location)) > 0 && trimspace(var.location) == var.location
    error_message = "Supply an Azure region without surrounding spaces."
  }
}

variable "tags" {
  description = "Cost and ownership tags for every managed resource."
  type        = map(string)
  nullable    = false
  validation {
    condition = alltrue([
      for key in ["cost_centre", "owner", "environment", "data_classification"] :
      try(length(trimspace(var.tags[key])) > 0, false)
    ])
    error_message = "GR-003 requires nonblank cost_centre, owner, environment and data_classification tags."
  }
}
