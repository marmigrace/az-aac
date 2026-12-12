module "this" {
  source = "../../modules/ai/microsoft-foundry"

  location            = var.location
  model               = var.model
  name                = var.name
  project_name        = var.project_name
  resource_group_name = var.resource_group_name
  tags                = var.tags
}
