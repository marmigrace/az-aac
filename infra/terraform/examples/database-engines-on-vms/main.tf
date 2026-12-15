module "service" {
  source             = "../../modules/data/database-engines-on-vms"
  host               = var.host
  tags               = var.tags
  virtual_machine_id = var.virtual_machine_id
  licence_review_ref = var.licence_review_ref
}
