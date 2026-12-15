module "service" {
  source = "../../modules/compute/vm-image-builder"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  identity_id         = var.identity_id
  build_subnet_id     = var.build_subnet_id
  container_subnet_id = var.container_subnet_id
  candidate_image_id  = var.candidate_image_id
  image_version       = var.image_version
  tags                = var.tags
}
