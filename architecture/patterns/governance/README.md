# Governance patterns

Identify the scope owner and review inherited effects before changing a subscription or assignment.

| Pattern | When to use it | Terraform | Runbook |
| --- | --- | --- | --- |
| [Cost Management](costmanagement-standard.md) | Reconcile a budget with its monthly export. Name the owner of unexplained differences. | Design only | [Runbook](../../runbooks/cost-management-operations.md) |
| [Management groups and subscriptions](managementgroups-standard.md) | Compare inherited policies and access before and after a proposed subscription move. | Design only | [Runbook](../../runbooks/management-groups-subscriptions-operations.md) |
| [Azure Policy](policy-standard.md) | Pilot an audit assignment in a bounded scope. Obtain separate approval before enforcement or remediation. | Design only | [Runbook](../../runbooks/azure-policy-operations.md) |

These are operating procedures. Record the previous scope, inherited access and rollback owner before any change.

Review [all twelve platform guardrails](../../standards/README.md#for-every-resource),
including [network isolation](../../standards/all-resources/GR-001-network-isolation.md),
[encryption](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[cost allocation](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
Check the [pattern index](../README.md) for maturity and the [coverage register](../../standards/all-resources/coverage.yaml) for policy gaps.
