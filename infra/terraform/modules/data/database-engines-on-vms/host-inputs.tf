variable "host" {
  description = "Optional single-zone Linux host. Use an approved image version and licence review. The owner installs and protects the database."
  type = object({
    engine              = string
    name                = string
    resource_group_name = string
    location            = string
    zone                = string
    size                = string
    image_version_id    = string
    image_review_ref    = string
    identity_id         = string
    subnet_id           = string
    admin_username      = string
    ssh_public_key      = string
    admin_cidr          = string
    client_cidr         = string
    data_disk_gib       = number
    log_disk_gib        = number
  })
  default = null

  validation {
    condition = var.host == null ? true : try(
      contains(["sqlserver", "oracle"], var.host.engine) &&
      can(regex("^[a-z][a-z0-9-]{1,30}[a-z0-9]$", var.host.name)) &&
      can(regex("^[A-Za-z0-9_-]{1,90}$", var.host.resource_group_name)) &&
      can(regex("^[a-z][a-z0-9]{1,39}$", var.host.location)) &&
      contains(["1", "2", "3"], var.host.zone) &&
      can(regex("^Standard_[A-Za-z0-9_-]+$", var.host.size)) &&
      can(regex("^[A-Za-z0-9][A-Za-z0-9._-]{3,63}$", var.host.image_review_ref)) &&
    alltrue([for size in [var.host.data_disk_gib, var.host.log_disk_gib] : size == floor(size) && size >= 4 && size <= 4095]), false)
    error_message = "Select sqlserver or oracle, a named zonal host, a reviewed image and two whole disk sizes from 4 to 4095 GiB."
  }

  validation {
    condition = var.host == null ? true : try(
      alltrue([for id in [var.host.image_version_id, var.host.identity_id, var.host.subnet_id] :
        can(regex("(?i)^/subscriptions/[a-f0-9]{8}(-[a-f0-9]{4}){3}-[a-f0-9]{12}/resourceGroups/[a-z0-9_.()-]+/providers/", id)) &&
        lower(split("/", id)[2]) == lower(split("/", var.host.subnet_id)[2])
      ]) &&
      can(regex("(?i)^/subscriptions/[^/]+/resourceGroups/[^/]+/providers/Microsoft[.]Compute/galleries/[a-z0-9_.-]+/images/[a-z0-9_.-]+/versions/[0-9]+[.][0-9]+[.][0-9]+$", var.host.image_version_id)) &&
      can(regex("(?i)^/subscriptions/[^/]+/resourceGroups/[^/]+/providers/Microsoft[.]ManagedIdentity/userAssignedIdentities/[a-z0-9_-]+$", var.host.identity_id)) &&
    can(regex("(?i)^/subscriptions/[^/]+/resourceGroups/[^/]+/providers/Microsoft[.]Network/virtualNetworks/[a-z0-9_.-]+/subnets/[a-z0-9_.-]+$", var.host.subnet_id)), false)
    error_message = "Use a pinned gallery image version, user-assigned identity and subnet in the same subscription."
  }

  validation {
    condition = var.host == null ? true : try(
      can(regex("^[a-z][a-z0-9_-]{2,30}$", var.host.admin_username)) &&
      !contains(["root", "admin", "administrator", "user", "test", "guest"], var.host.admin_username) &&
      can(regex("^ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAI[A-Za-z0-9+/]{43}$", var.host.ssh_public_key)) &&
      var.host.admin_cidr != var.host.client_cidr &&
      alltrue([for host in [var.host.admin_cidr, var.host.client_cidr] :
        host == "${cidrhost(host, 0)}/32" &&
        can(regex("^(10[.]|172[.](1[6-9]|2[0-9]|3[01])[.]|192[.]168[.]|192[.]0[.]2[.]|198[.]51[.]100[.]|203[.]0[.]113[.])", host))
    ]), false)
    error_message = "Use a named administrator, one Ed25519 public key without a comment, and distinct private or documentation IPv4 /32 hosts for admin and client access."
  }
}
