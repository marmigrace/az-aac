# Single-service Kubernetes Service root

Calls only the [Kubernetes Service module](../../modules/containers/kubernetes-service/README.md).
Supply every variable at runtime; none has a real default. Configure an approved
remote backend before any deployment, and never commit state, plans or real IDs.

```sh
terraform init -backend=false
terraform validate
terraform test
```

Tests use mock providers and do not contact Azure.
