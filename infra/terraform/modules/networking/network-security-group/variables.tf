variable "name" {
  description = "New security group name."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[A-Za-z0-9]([A-Za-z0-9_.-]{0,78}[A-Za-z0-9_])?$", var.name))
    error_message = "Use a 1 to 80 character security group name beginning with a letter or digit."
  }
}

variable "resource_group_name" {
  description = "Existing resource group."
  type        = string
  nullable    = false
  validation {
    condition     = can(regex("^[A-Za-z0-9_().-]{1,90}$", var.resource_group_name)) && !endswith(var.resource_group_name, ".")
    error_message = "Supply an existing resource group name without spaces, a trailing period or a resource ID."
  }
}

variable "subnet_cidr" {
  description = "Canonical IPv4 prefix of the single local workload subnet."
  type        = string
  nullable    = false
  validation {
    condition = try(
      can(cidrnetmask(var.subnet_cidr)) &&
      can(regex(local.workload_pattern, var.subnet_cidr)) &&
    cidrhost(var.subnet_cidr, 0) == split("/", var.subnet_cidr)[0], false)
    error_message = "Use a canonical private workload IPv4 prefix or a documentation subnet."
  }
}

variable "peer_cidrs" {
  description = "Complete list of disjoint remote peer prefixes, including the hub where applicable."
  type        = list(string)
  nullable    = false
  validation {
    condition = length(var.peer_cidrs) > 0 && alltrue([for p in var.peer_cidrs : try(
    can(cidrnetmask(p)) && can(regex(local.workload_pattern, p)) && cidrhost(p, 0) == split("/", p)[0], false)])
    error_message = "Supply one or more canonical private peer prefixes or documentation subnets."
  }
  validation {
    condition = try(alltrue(flatten([
      for i, a in concat([var.subnet_cidr], var.peer_cidrs) : [for j, b in concat([var.subnet_cidr], var.peer_cidrs) :
        i == j || cidrhost("${split("/", a)[0]}/${split("/", b)[1]}", 0) != cidrhost(b, 0)
      ]
    ])), false)
    error_message = "Local and peer prefixes must not overlap or repeat."
  }
}

locals {
  # This candidate accepts private /16 to /29 networks or documentation /24 to /29.
  workload_pattern = "^((10[.]|172[.](1[6-9]|2[0-9]|3[01])[.]|192[.]168[.]).*/(1[6-9]|2[0-9])|(192[.]0[.]2|198[.]51[.]100|203[.]0[.]113)[.][0-9]+/2[4-9])$"
}

variable "rules" {
  description = "Approved one-way initiations. Each allow maps one pair of hosts and one destination port to a flow record. Supply [] to deny all listed peers."
  type = list(object({
    name             = string
    priority         = number
    direction        = string
    protocol         = string
    local_cidr       = string
    peer_cidr        = string
    destination_port = number
    flow_id          = string
  }))
  nullable = false
  validation {
    condition = try(alltrue([for r in var.rules :
      can(regex("^[A-Za-z0-9]([A-Za-z0-9_.-]{0,78}[A-Za-z0-9_])?$", r.name)) &&
      !contains(["deny-peer-inbound", "deny-peer-outbound"], lower(r.name)) &&
      can(regex("^[A-Za-z0-9][A-Za-z0-9_.-]{0,139}$", r.flow_id)) &&
      contains(["Inbound", "Outbound"], r.direction) && contains(["Tcp", "Udp"], r.protocol) &&
      floor(r.priority) == r.priority && r.priority >= 100 && r.priority <= 4094 &&
      floor(r.destination_port) == r.destination_port && r.destination_port >= 1 && r.destination_port <= 65535
    ]), false)
    error_message = "Use a valid non-reserved name and flow reference, Inbound or Outbound, Tcp or Udp, priority 100 to 4094 and port 1 to 65535."
  }
  validation {
    condition = try(
      length(distinct([for r in var.rules : lower(r.name)])) == length(var.rules) &&
      length(distinct([for r in var.rules : r.priority])) == length(var.rules) &&
    length(distinct([for r in var.rules : jsonencode([r.direction, r.protocol, r.local_cidr, r.peer_cidr, r.destination_port])])) == length(var.rules), false)
    error_message = "Rule names, priorities and directional flow tuples must be unique."
  }
  validation {
    condition = try(alltrue([for r in var.rules :
      r.local_cidr == "${cidrhost(r.local_cidr, 0)}/32" &&
      r.peer_cidr == "${cidrhost(r.peer_cidr, 0)}/32" &&
      cidrhost("${cidrhost(r.local_cidr, 0)}/${split("/", var.subnet_cidr)[1]}", 0) == cidrhost(var.subnet_cidr, 0) &&
      anytrue([for p in var.peer_cidrs : cidrhost("${cidrhost(r.peer_cidr, 0)}/${split("/", p)[1]}", 0) == cidrhost(p, 0)])
    ]), false)
    error_message = "Allow only a local /32 inside the workload subnet and a remote /32 inside one declared peer."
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
