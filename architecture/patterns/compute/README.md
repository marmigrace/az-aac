# Compute patterns

The VM and scale set patterns use existing network and identity resources. The examples have only run with mock providers.

| Pattern | Maturity |
| --- | --- |
| [Run one private Ubuntu virtual machine in an availability zone](compute-vm-standard.md) | Guidance with an offline example |
| [Roll out stateless Linux workers in a Flexible scale set](compute-vmss-standard.md) | Guidance with an offline example |

Use the [pooled desktop pattern](virtualdesktop-standard.md) to review the host pool, workspace and desktop group.
The [example](../../../infra/terraform/examples/virtual-desktop/README.md) accepts an existing subnet and host inventory.
The host owner supplies the VMs, image, registration and profiles. Rehearse a login, drain and restore before relying on the service.

Check the [compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md) and the [pattern index](../README.md).
Review [network isolation](../../standards/all-resources/GR-001-network-isolation.md),
[encryption](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[cost allocation](../../standards/all-resources/GR-003-mandatory-finops-tags.md) for the control plane and hosts separately.
