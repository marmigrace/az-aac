module "service" {
  source                = "../../modules/data/container-storage"
  cluster_id            = var.cluster_id
  upgrade_rehearsal_ref = var.upgrade_rehearsal_ref
  workload_class        = var.workload_class
}
