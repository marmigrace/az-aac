module "service" {
  source             = "../../modules/data/database-engines-on-vms"
  tags               = var.tags
  virtual_machine_id = var.virtual_machine_id
  licence_review_ref = var.licence_review_ref
}
