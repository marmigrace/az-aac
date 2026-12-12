# AI patterns

Choose the service boundary first. Each pattern has a separate example and requires owner approval before any Azure test.

| Need | Pattern | What remains outside Terraform |
| --- | --- | --- |
| Set up an account and project | [Microsoft Foundry](foundry-standard.md) | Confirm model eligibility, instant access, deployment approval and consumer budgets. The default creates no model deployment. |
| Host a private search index | [AI Search](search-standard.md) | Supply access grants, load synthetic records and prove the index can be rebuilt. |
| Restrict one existing API to an approved model | [AI gateway](gateway-standard.md) | Supply the parent gateway, operation and backend. Confirm inherited controls, request denials and log redaction. |

Review [network isolation](../../standards/all-resources/GR-001-network-isolation.md),
[encryption](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[cost allocation](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
Check the [deployment handover](../../../docs/architecture/connectivity-desktop-ai/claude-handover.md)
for prerequisites and the [pattern index](../README.md) for maturity.
