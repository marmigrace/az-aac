# Data patterns

Scope: data storage and protection. No pattern here has been deployed to Azure.

- [Private, highly available PostgreSQL flexible server](private-postgresql-flexible-server.md):
  buildable. A
  [module](../../../infra/terraform/modules/data/postgresql-flexible-server/README.md),
  [single-service root](../../../infra/terraform/examples/postgresql-flexible-server/README.md)
  and [Azure test kit](../../../infra/tests/azure/postgresql-flexible-server/README.md)
  exist. Control coverage is in the
  [coverage register](../../standards/all-resources/coverage.yaml). The kit has
  not been run.
- [Private shared object storage with Azure Blob Storage](blob-standard.md):
  guidance only, no Terraform yet.
- [Private Azure SQL Database](azuresql-standard.md) has a [General Purpose example](../../../infra/terraform/examples/azure-sql/README.md). Managed Instance needs its own design.
- [Private Azure Files](files-standard.md) has a [single-share SMB example](../../../infra/terraform/examples/azure-files/README.md). Confirm a separate recovery copy before adoption.

Assess [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md), plus workload
guardrails. Document data protection, recovery, access and connectivity
dependencies. See the [database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
and [pattern index](../README.md).
