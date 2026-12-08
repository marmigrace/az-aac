# Data patterns

Scope: data storage and protection. No pattern is deployable here yet.

- [Private, highly available PostgreSQL flexible server](private-postgresql-flexible-server.md):
  guidance. A
  [module](../../../infra/terraform/modules/data/postgresql-flexible-server/README.md)
  and [single-service root](../../../infra/terraform/examples/postgresql-flexible-server/README.md)
  exist; there are no policy checks and nothing is tested in Azure.

Assess [GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md), plus workload
guardrails. Document data protection, recovery, access and connectivity
dependencies. See the [database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
and [pattern index](../README.md).
