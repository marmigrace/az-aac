variable "nvme_pool" {
  description = "Optional dedicated Linux user pool and disposable workload. Check free NVMe capacity per node and confirm the cluster owner reviewed the pool-specific storage class."
  type = object({
    name             = string
    vm_size          = string
    node_count       = number
    subnet_id        = string
    tags             = map(string)
    class_review_ref = string
    namespace        = string
    image            = string
    size_gib         = number
  })
  default = null
}
