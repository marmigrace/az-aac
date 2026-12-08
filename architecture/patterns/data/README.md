# Data patterns

Scope: data storage and protection. No pattern is deployable here yet.

- [Private, highly available PostgreSQL flexible server](private-postgresql-flexible-server.md):
  guidance. A
  [module](../../../infra/terraform/modules/data/postgresql-flexible-server/README.md)
  and [single-service root](../../../infra/terraform/examples/postgresql-flexible-server/README.md)
  exist; control coverage is in the
  [coverage register](../../standards/all-resources/coverage.yaml) and nothing is tested in
  Azure.
- [Private shared object storage with Azure Blob Storage](blob-standard.md):
  guidance only, no Terraform yet.

Assess [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md), plus workload
guardrails. Document data protection, recovery, access and connectivity
dependencies. See the [database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
and [pattern index](../README.md).
