# Compute patterns

Choose the runtime, then check the network path, release process and rollback plan.

| Pattern | When to use it | Terraform | Runbook |
| --- | --- | --- | --- |
| [App Service](appservice-standard.md) | Host a private Python application. Supply its release, private endpoint and health check. | [Example](../../../infra/terraform/examples/app-service/README.md) | [Runbook](../../runbooks/app-service-operations.md) |
| [Arc-enabled servers](arcservers-standard.md) | Onboard an existing server and verify agent health independently of the guest. | Design only | [Runbook](../../runbooks/arc-enabled-servers-operations.md) |
| [Batch](batch-standard.md) | Prepare a Batch account. Supply private nodes, pools, tasks and outbound access separately. | [Example](../../../infra/terraform/examples/batch/README.md) | [Runbook](../../runbooks/batch-operations.md) |
| [Virtual Machines](compute-vm-standard.md) | Run one private Ubuntu virtual machine in an availability zone. | [Example](../../../infra/terraform/examples/virtual-machines/README.md) | [Runbook](../../runbooks/virtual-machines-operations.md) |
| [VM Scale Sets](compute-vmss-standard.md) | Roll out stateless Linux workers in a Flexible scale set. | [Example](../../../infra/terraform/examples/vm-scale-sets/README.md) | [Runbook](../../runbooks/vm-scale-sets-operations.md) |
| [DevTest Labs](devtestlabs-standard.md) | Schedule shutdown in an existing lab. Check individual overrides and reminders. | [Component only](../../../infra/terraform/examples/devtest-labs/README.md) | [Runbook](../../runbooks/devtest-labs-operations.md) |
| [Functions](functions-standard.md) | Run a Python event handler on Flex Consumption. Verify package storage and host permissions. | [Example](../../../infra/terraform/examples/functions/README.md) | [Runbook](../../runbooks/functions-operations.md) |
| [VM Image Builder](imagebuilder-standard.md) | Register a template. Authorise the candidate build and promotion separately. | [Example](../../../infra/terraform/examples/vm-image-builder/README.md) | [Runbook](../../runbooks/vm-image-builder-operations.md) |
| [Azure Virtual Desktop](virtualdesktop-standard.md) | Publish a pooled desktop. Supply hosts, registration, profiles and an existing subnet. | [Example](../../../infra/terraform/examples/virtual-desktop/README.md) | [Runbook](../../runbooks/virtual-desktop.md) |

Start with the [compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md). For pooled desktops, rehearse user sign-in, host drain and profile recovery.

Review [network isolation](../../standards/all-resources/GR-001-network-isolation.md),
[encryption](../../standards/all-resources/GR-002-encryption-and-tls.md),
[cost allocation](../../standards/all-resources/GR-003-mandatory-finops-tags.md) and
[secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md).
Check the [pattern index](../README.md) for maturity and the [coverage register](../../standards/all-resources/coverage.yaml) for policy gaps.
