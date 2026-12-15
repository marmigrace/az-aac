variable "network_rules" {
  type = map(object({
    source_cidr      = string
    destination_cidr = string
    protocol         = string
    destination_port = number
  }))
  description = "Reviewed one-way initiations keyed by flow reference. Exact IPv4 /32 hosts and a single TCP or UDP destination port. Empty keeps the existing default-deny profile."
  default     = {}
  nullable    = false

  validation {
    condition = try(length(var.network_rules) <= 100 && length(distinct([for key in keys(var.network_rules) : lower(key)])) == length(var.network_rules) && alltrue([for name, flow in var.network_rules :
      can(regex("^[A-Za-z0-9][A-Za-z0-9_.-]{0,79}$", name)) &&
      contains(["TCP", "UDP"], flow.protocol) &&
      floor(flow.destination_port) == flow.destination_port && flow.destination_port >= 1 && flow.destination_port <= 65535 &&
      alltrue([for host in [flow.source_cidr, flow.destination_cidr] :
        can(cidrnetmask(host)) && host == "${cidrhost(host, 0)}/32" &&
        can(regex("^(10[.]|172[.](1[6-9]|2[0-9]|3[01])[.]|192[.]168[.]|192[.]0[.]2[.]|198[.]51[.]100[.]|203[.]0[.]113[.])", host))
      ])
    ]) && length(distinct([for flow in var.network_rules : jsonencode(flow)])) == length(var.network_rules), false)
    error_message = "Use at most 100 distinct reviewed flows with valid names, private or documentation IPv4 /32 hosts, TCP or UDP and one port from 1 to 65535."
  }
}
