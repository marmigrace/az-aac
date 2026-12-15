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
}
