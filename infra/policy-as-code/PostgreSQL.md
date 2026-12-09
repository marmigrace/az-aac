# PostgreSQL flexible server guardrail coverage

These are partial controls, not full implementations of the guardrails. No
Azure Policy definition is deployed or assigned.

The [module](../terraform/modules/data/postgresql-flexible-server/README.md)
uses the Azure Verified Module
`Azure/avm-res-dbforpostgresql-flexibleserver/azurerm` 0.3.0, which creates
`azurerm` resources. The controls match
`azurerm_postgresql_flexible_server`, its `_configuration` and
`_firewall_rule` resources, and `azurerm_private_endpoint`.

| Guardrail | Checked | Not checked |
| --- | --- | --- |
| GR-001 (`CKV_AAC_PG_001`) | Public network access is explicitly disabled. There are no firewall rules. | Private endpoint existence and approval, VNet integration, private DNS, routing, outbound paths and reachability. |
| GR-002 (`CKV_AAC_PG_002`) | `require_secure_transport` is `on` and `ssl_min_protocol_version` is `TLSv1.2` or `TLSv1.3`. | Encryption at rest, customer-managed keys, cipher suites, client certificate verification and authentication method. |
| GR-003 (`CKV_AAC_PG_003`) | Four required tags on the server and on PostgreSQL private endpoints. | Approved values, sensitive content, other resources and cost allocation. |

## Requirements and guardrails

Each guardrail control traces to one requirement in the
[PostgreSQL standard](../../architecture/standards/postgresql.md). The other
requirements have no policy control. The server settings are asserted on the
planned server by
`infra/policy-as-code/opa/tests/test_postgresql_planned_server.py`.

| Guardrail | Requirement |
| --- | --- |
| GR-001 | PG-STD-001 |
| GR-002 | PG-STD-003 |
| GR-003 | PG-STD-008 |

PG-STD-002, 004, 005, 006, 007, 009, 010 and 011 have no policy control. That
is a gap.

## Differences between the controls

- OPA requires both TLS parameters to be declared for each server, in the same
  module instance. A known `server_id` must be that server's ID. For a new
  server `server_id` is unknown until apply, so the parameter is matched by
  module. Two new servers in one module instance therefore fail: use one
  module instance for each server. An unknown `server_id` that points at a
  server outside the module still counts, which the plan does not show.
  Checkov checks only the parameters that are declared, so a missing parameter
  does not fail Checkov. Checkov also misses a parameter name taken from
  another resource's output; OPA fails it.
- Both treat a private endpoint as a PostgreSQL endpoint when its target
  subresource is unknown. Checkov also does this when no subresource is
  visible, because it cannot see which values are unknown.
- Values that are unknown or absent fail, even where Azure's default is safe.
  Microsoft documents that TLS 1.0 and 1.1 are
  [denied by default](https://learn.microsoft.com/azure/postgresql/security/security-tls).
- `azapi` resources and templates written with other tools are not matched.
- OPA reads Terraform show plan JSON. An empty or malformed plan produces no
  denials, so confirm that the expected server is in the plan.

## Azure Policy

| Definition | Source for the fields |
| --- | --- |
| `GR-001-postgresql-public-access.json` | Alias used by the Microsoft built-in [public access policy](https://github.com/Azure/azure-policy/blob/master/built-in-policies/policyDefinitions/SQL/PostgreSQL_FlexibleServers_DisablePublicNetworkAccess_Audit.json). The firewall rule condition uses the resource type only. |
| `GR-002-postgresql-tls.json` | The `configurations/value` alias and values used by the Microsoft built-ins `FlexibleServers_EnableSSL_AINE.json` and `FlexibleServers_MinTLS_AINE.json`. |
| `GR-003-postgresql-tags.json` | Tag fields, and the private endpoint `groupIds` alias used by Microsoft built-in private DNS policies. |

The GR-002 definition evaluates the configuration child resources directly.
Whether a compliance scan lists existing configurations this way is not
verified. For audit of existing servers, consider assigning the two built-ins
above, which use `AuditIfNotExists` from the server. The GR-003 definition
does not cover manual private endpoint connections, whose alias was not
verified, and does not reject whitespace-only values. All three definitions
default to `Audit`, which does not prevent creation.

**The aliases in all three definitions are unverified.** None was checked
against Microsoft's alias list, and no definition has been evaluated in Azure.
Each file says so in its `aliasStatus` metadata. Verify the aliases and assign
the definitions before relying on them.

## Test fixtures and local checks

The Checkov and OPA fixtures are synthetic. They follow the resource shapes in
the module source, not a real plan, because an `azurerm` plan needs an Azure
sign-in. The module's plan with mock providers, which makes no Azure call,
contains `azurerm_postgresql_flexible_server`, two
`azurerm_postgresql_flexible_server_configuration` resources, the Microsoft
Entra administrator and one `azurerm_private_endpoint`. The OPA policy found the
server and both taggable resources in it and denied nothing. That plan was
the test output, not `terraform show -json`, so Checkov could not read it and
was not run on it. Run these controls against a real plan before relying on
them.

```sh
opa test infra/policy-as-code/opa/postgresql -v
python -m pytest -q infra/policy-as-code/checkov/postgresql
checkov -f <plan.json> --framework terraform_plan --external-checks-dir infra/policy-as-code/checkov/postgresql/checks --check CKV_AAC_PG_001,CKV_AAC_PG_002,CKV_AAC_PG_003 --skip-download
terraform show -json <plan-file> | opa eval --stdin-input --data infra/policy-as-code/opa/postgresql --fail-defined 'data.postgresql.guardrails.deny[_]'
```

The pytest plan tests for OPA are skipped unless `opa` is on `PATH` or `OPA`
names it. Protect plan files and plan JSON as sensitive.
