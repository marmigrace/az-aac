variable "volume_profile" {
  description = "Optional second phase after the directory owner configures Kerberos and the network owner verifies Microsoft.Netapp/volumes delegation. Use a private review record reference."
  type = object({
    subnet_id         = string
    directory_review  = string
    delegation_review = string
    daily_backups     = number
    volumes = map(object({
      quota_gib    = number
      client_hosts = set(string)
      writable     = optional(bool, false)
    }))
  })
  default = null

  validation {
    condition = var.volume_profile == null ? true : try(
      can(regex("^/subscriptions/[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}/resourceGroups/[^/ ]+/providers/Microsoft[.]Network/virtualNetworks/[^/ ]+/subnets/[^/ ]+$", var.volume_profile.subnet_id)) &&
      length(trimspace(var.volume_profile.directory_review)) >= 8 &&
      length(trimspace(var.volume_profile.delegation_review)) >= 8 &&
      floor(var.volume_profile.daily_backups) == var.volume_profile.daily_backups &&
    var.volume_profile.daily_backups >= 2 && var.volume_profile.daily_backups <= 1019, false)
    error_message = "Provide the full subnet ID, directory and delegation reviews and a whole daily retention from 2 to 1019."
  }

  validation {
    condition = var.volume_profile == null ? true : try(
      length(var.volume_profile.volumes) > 0 &&
      alltrue([for name, volume in var.volume_profile.volumes :
        can(regex("^[a-z][a-z0-9]{2,23}$", name)) &&
        volume.quota_gib >= 100 && volume.quota_gib <= 102400 && floor(volume.quota_gib) == volume.quota_gib &&
        length(volume.client_hosts) >= 1 && length(volume.client_hosts) <= 5 &&
        alltrue([for host in volume.client_hosts :
          host == "${cidrhost(host, 0)}/32" && can(regex("^(10[.]|172[.](1[6-9]|2[0-9]|3[01])[.]|192[.]168[.]|192[.]0[.]2[.]|198[.]51[.]100[.]|203[.]0[.]113[.])", host))
        ])
      ]) &&
      sum([for volume in var.volume_profile.volumes : volume.quota_gib]) +
    max([for volume in var.volume_profile.volumes : volume.quota_gib]...) <= var.pool_size_tib * 1024, false)
    error_message = "Supply named volumes of 100 to 102400 whole GiB with one to five private or documentation IPv4 /32 clients each. Reserve enough pool space to restore the largest volume."
  }
}
