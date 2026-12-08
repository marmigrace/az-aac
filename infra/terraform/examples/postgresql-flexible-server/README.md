# Single-service PostgreSQL root

Calls only the [PostgreSQL module](../../modules/data/postgresql-flexible-server/README.md).
Supply every variable at runtime. Configure an approved remote backend before
any deployment, and never commit state, plans or real IDs.

```sh
terraform init -backend=false
terraform validate
terraform test
```

Tests use mock providers and do not contact Azure.
