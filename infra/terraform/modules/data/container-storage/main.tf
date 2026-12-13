resource "azurerm_kubernetes_cluster_extension" "this" {
  name           = "acstor"
  cluster_id     = var.cluster_id
  extension_type = "microsoft.azurecontainerstoragev2"
}
