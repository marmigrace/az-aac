module "service" {
  source = "../../modules/ai/ai-services"

  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
}
