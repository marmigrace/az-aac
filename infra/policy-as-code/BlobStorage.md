# Blob storage guardrail coverage

These are partial controls, not full implementations of the guardrails. No
Azure Policy definition is deployed or assigned. The Azure Policy aliases are not
verified against Azure.

The [module](../terraform/modules/data/blob-storage/README.md) uses `azurerm`.
The controls match `azurerm_storage_account`, `azurerm_private_endpoint` and
`azurerm_management_lock`. Accounts declared with `azapi` or another tool, such
as the Azure Verified Module, are not matched.

| Guardrail | Checked | Not checked |
| --- | --- | --- |
| GR-001 (`CKV_AAC_BLOB_001`) | Public network access is explicitly disabled on the storage account. | Private endpoint existence and approval, private DNS, firewall rules, trusted-services bypass, routing and reachability. |
| GR-002 (`CKV_AAC_BLOB_002`) | Minimum TLS version is 1.2 or higher, and secure transfer is explicitly required. | Encryption at rest, customer-managed keys, cipher suites, client TLS behaviour and role assignments. |
| GR-003 (`CKV_AAC_BLOB_003`) | Four required tags on the storage account and on a private endpoint for the blob service. | Approved values, sensitive content, other resources and cost allocation. |
| GR-004 (`CKV_AAC_BLOB_004`) | Shared Key and anonymous blob access are disabled on the account. | Effective grants, delegated tokens and container behaviour. |

## Requirement controls

This OPA control traces to a requirement in the standard, not to a guardrail, so
it is not in the guardrail coverage register.

| Control | Requirement | Checked | Not checked |
| --- | --- | --- | --- |
| `BLOB_STD_006.rego` | BLOB-STD-006 | Each planned storage account has a `CanNotDelete` management lock in the same module, or a lock whose known scope is the account ID. | Which resource a lock in the same module points at when the plan cannot tell. Locks made outside Terraform. |

BLOB-STD-004, 005, 007, 009, 010 and 011 have no policy control. The
module tests prove them against mock providers only.

The Checkov and OPA plan tests use plans built by hand, not plans saved from
Terraform. A plan saved from a real subscription is stronger evidence.
