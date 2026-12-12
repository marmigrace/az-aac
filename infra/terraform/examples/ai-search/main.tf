module "this" {
  source = "../../modules/ai/ai-search"

  location            = var.location
  name                = var.name
  partitions          = var.partitions
  replicas            = var.replicas
  resource_group_name = var.resource_group_name
  tags                = var.tags
}
