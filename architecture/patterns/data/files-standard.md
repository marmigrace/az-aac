---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-06-13'
---

# A private Azure Files share for Windows clients

Guidance, version 0.1, 13 December 2026. Proposed owner, storage platform team.
Catalogue `data-files-standard`. Azure deployment, mount and recovery tests are **NOT RUN**.

**Protect files before accepting data.** Share soft delete cannot undo a file overwrite.
The [Azure Backup support matrix](https://learn.microsoft.com/en-us/azure/backup/azure-file-share-support-matrix)
requires account key access. This profile disables it. Prove an independent copy and isolated restore before onboarding.
If you require Azure Backup, stop and review a different design.

## Use this pattern?

Use this for a small, intermittent workload whose domain-joined Windows clients need a managed Server Message Block (SMB) 3.1.1 share.
The [module](../../../infra/terraform/modules/data/azure-files/README.md)
creates a dedicated Standard StorageV2 account with [zone-redundant storage](https://learn.microsoft.com/en-us/azure/storage/files/files-redundancy),
one classic `Microsoft.Storage` share, a file private endpoint, a private DNS zone group, file service logs and an account deletion lock.

Use the [storage selection guide](../../tech-select-guide/technology-selection-guide-storage.md)
and [reference architecture](../../reference-architectures/data/azure-files-platform.md) to compare client, cost and recovery needs.
You supply the domain, clients, network, Domain Name System (DNS), permissions, monitoring response and recovery copies.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| Applications need Network File System (NFS), mixed protocols or `Microsoft.FileShares` | The resource and permissions here cover classic SMB only | Assess a separate share or a dual-protocol service |
| Clients cannot use Kerberos or encrypted SMB 3.1.1 | The account rejects older protocols and account key mounts | Upgrade clients or design a separate authorised profile |
| You need guaranteed throughput or sustained heavy activity | Account limits and transaction charges can dominate | Benchmark provisioned v2 before choosing |

Microsoft's [billing guidance](https://learn.microsoft.com/en-us/azure/storage/files/understanding-billing) prefers provisioned v2.
Choose this pay-as-you-go, transaction-optimised tier only when measured use supports it.
Compare occupied capacity, operations, throughput and transfers against provisioned rates.
Include the endpoint, retained data, protected copies, Defender, monitoring and any incremental domain cost.

### What you supply

Use the [Azure Files example](../../../infra/terraform/examples/azure-files/) with protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `location` | Existing group and subscription, public Azure region supporting the selected redundancy | Platform |
| `name`, `share_name`, `private_endpoint_name` | Available account name, new share name and unique endpoint name | Platform |
| `quota_gib` | Whole gibibytes from 1 to 5,120. This local limit is below [Azure's scale target](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-scale-targets) | Workload owner |
| `share_delete_retention_days` | Whole days from 7 to 365, default 7. Confirm the recovery window first | Data owner |
| `private_endpoint_subnet_id`, `private_dns_zone_id` | Subnet in the endpoint region and existing [file zone](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns) `privatelink.file.core.windows.net` | Network |
| `log_analytics_workspace_id`, `tags` | Monitored workspace and approved, non-blank `cost_centre`, `owner`, `environment`, `data_classification` | Operations and cost owner |
| Deployer identity | Manage account, share, endpoint, zone group, diagnostics and lock. Join subnet and zone. Review provider key-listing access separately | Access administrator |
| State backend | Restricted AzureRM backend with Microsoft Entra authentication. Separate state key for each test | Platform |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Account replacement or deletion | Data and account-local recovery options may disappear together | Reject replacement until an independent restore passes. A [lock](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources) stops control plane deletion, while permitted file writes and deletes can continue |
| [Share name or protocol](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/storage_share) | Replacement can strand clients and data | Copy to a separate destination, validate permissions and retain the source through cutover |
| [Soft delete window](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-prevent-file-share-deletion) | Extending it cannot save a share that expired under its original window | Confirm the window before deletion. Rehearse recovery on synthetic data |
| Account security changes | Client sessions can fail on reconnect | Test encrypted remounts and denied users before rollout |

## Logical diagram

Follow the Windows client's name lookup and mount to the storage service.
The diagram shows the proposed private share, version 0.1, owned by the storage platform team.

![Windows client using private name resolution, Kerberos and an encrypted mount through a file private endpoint](../../diagrams/files-standard.drawio.svg)

[Editable diagram](../../diagrams/files-standard.drawio). The endpoint sits in the subnet.
The managed account stays outside it. Domain authentication, share permissions and file permissions each need separate proof.

## Assumptions, dependencies and constraints

This profile assumes existing network, directory and recovery services.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| [Microsoft Entra Domain Services](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-identity-auth-domain-services-enable) | Identity | Confirm managed domain health, password hash synchronisation, synchronised principals and domain-joined clients. Confirm AES-256 support on the account's domain object before mounting |
| [Share permissions](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-identity-assign-share-level-permissions) | Data owner | Grant approved groups Storage File Data SMB Share Reader or Storage File Data SMB Share Contributor at share scope. No default grant |
| [Directory permissions](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-identity-configure-file-level-permissions) | Identity | Give a separate administrator temporary Storage File Data SMB Admin access at share scope. Set Windows access controls, remove the grant and verify effective permissions |
| [Private path](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-networking-overview) | Network | Link or forward DNS for each client. Resolve the ordinary account host to the file endpoint. Permit [TCP 445](https://learn.microsoft.com/en-us/azure/storage/files/storage-how-to-use-files-windows) only from approved clients |
| [SMB security](https://learn.microsoft.com/en-us/azure/storage/files/files-smb-protocol) | Client owner | Verify Kerberos, AES-256 tickets and AES-128-GCM or AES-256-GCM channel encryption. Test the application identity |
| [Effective encryption](https://learn.microsoft.com/en-us/azure/storage/files/files-encryption-in-transit) | Storage | Require secure transfer. If the separate SMB encryption setting is unset, secure transfer controls it. Reject an explicit SMB override disabling encryption |
| Protected copy | Recovery owner | Prove an independent copy preserves content, ownership and access controls. Block onboarding if unavailable |

## Build it

Azure steps are untested. Use them only after foundation proof, owner approval and a cost check.

1. Confirm the subscription, domain, endpoint prerequisites and provider registrations. Set `BACKEND_FILE` and `INPUT_FILE` to protected absolute paths.
2. Run `terraform init -input=false -backend-config="$BACKEND_FILE"` in the example, then `terraform validate`. Confirm AzureRM 4.81.0 and the unique state key.
3. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out=trial.tfplan`. Inspect `terraform show trial.tfplan` privately. Reject unapproved replacements, missing lock, key access, public routes or an endpoint targeting anything other than `file`.
4. Run the [account policy checks](../../../infra/policy-as-code/BlobStorage.md) on that saved plan in a protected directory. Confirm the account matched. Check endpoint tags, domain, share and encryption manually.
5. Apply only the authorised file with `terraform apply -input=false trial.tfplan`. Match `storage_account_id`, `share_id` and `private_endpoint_id` to the intended inventory. Confirm an approved endpoint connection.
6. Assign permissions, enable protection and run the [client and recovery tests](../../runbooks/azure-files.md). Require a successful mount, explicit denials, alert receipts and both restore results before handing over.

## Requirement inheritance

The [Azure Files standard](../../standards/azure-files.md) applies.
Inheritance includes operator tasks. Check the [guardrail register](../../standards/all-resources/coverage.yaml) for automation limits.

| ID | Disposition | Reason |
| --- | --- | --- |
| AFS-STD-001 | Inherited | Disable account public access and bypass. Prove external denial |
| AFS-STD-002 | Inherited | Target the file service and shared private DNS zone. Check client resolution |
| AFS-STD-003 | Not applicable | This share has no NFS mounts |
| AFS-STD-004 | Inherited | Use Domain Services and Kerberos only. Test share and file permissions |
| AFS-STD-005 | Not applicable | NFS root mapping does not apply to SMB |
| AFS-STD-006 | Inherited | Require secure transfer and SMB encryption. Verify negotiation and refusal |
| AFS-STD-007 | Not applicable | No NFS transport exists |
| AFS-STD-008 | Inherited | Require zone redundancy and rehearse client reconnection |
| AFS-STD-009 | Inherited | Set account share retention and restore a disposable share |
| AFS-STD-010 | Inherited | Recover an overwritten file to an isolated target. Compare bytes, owner and access |
| AFS-STD-011 | Not applicable | Azure Backup requires account key access. This profile keeps it off. Recheck eligibility before each adoption |
| AFS-STD-012 | Not applicable | This requirement covers NFS. A separate protected SMB copy remains a design prerequisite |
| AFS-STD-013 | Inherited | Operations alerts on sustained account throttling and tests delivery |
| AFS-STD-014 | Inherited | Security monitors access changes and tests a reversible change |
| AFS-STD-015 | Inherited | Enable [Defender for Storage](https://learn.microsoft.com/en-us/azure/defender-for-cloud/support-matrix-defender-for-storage) for Standard SMB activity monitoring. Do not assume malware scanning |
| AFS-STD-016 | Inherited | Fix the share protocol to SMB and require version 3.1.1 |
| AFS-STD-017 | Inherited | Rehearse remounts before every security change |
| AFS-STD-018 | Inherited | Compare measured usage and transaction cost with provisioned v2 |
| AFS-STD-019 | Inherited | Apply required tags to account and endpoint. Record parent allocation for untaggable children |

## Run it

The storage team manages capacity and [file service monitoring](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-monitoring).
The workload owner manages client behaviour and validates restored data.

| Alert | Signal | Note |
| --- | --- | --- |
| Throttling or quota risk | [Transactions by response type and file capacity](https://learn.microsoft.com/en-us/azure/storage/files/storage-files-monitoring-reference) | This pay-as-you-go account lacks a share dimension. Keep one share per account |
| Access change or failed recovery | Activity log, file service logs and copy history | Follow the [untested runbook](../../runbooks/azure-files.md). Validate actual access separately |

| Well-Architected pillar | Change | How to do it safely |
| --- | --- | --- |
| Reliability | Retention or retirement | Confirm independent recovery and disposal authority before unlocking |
| Security | Account settings | Rehearse remounts with all supported clients and repeat denial tests |
| Cost Optimization | Billing model | Compare actual usage with provisioned rates before planning migration |
| Operational Excellence | Alert routing | Confirm an operator receives the account and affected share details |
| Performance Efficiency | Quota | Measure capacity and request rates separately. More space alone cannot fix throttling |

## Gaps and limits

Existing Blob Checkov, Open Policy Agent tests and Azure Policy definitions cover parts of GR-001 to GR-003 on the account.
They cannot prove permissions, file endpoint coverage, effective encryption or recovery.
No live assignment, cost, region, mount, performance or restore is verified. Logs and Terraform state can contain sensitive information.

## Sources

- [Recommended network decision](../../standards/decisions/0001-hub-spoke-private-link-networking.md), [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
- Supporting standards cover [private connectivity](../../standards/private-connectivity.md), [virtual networks](../../standards/virtual-network.md), [monitoring](../../standards/azure-monitor.md), [Log Analytics](../../standards/log-analytics.md), [Defender](../../standards/defender-for-cloud.md) and [backup](../../standards/backup.md).
- [Pinned storage account provider](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/storage_account), [share creation code](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/storage/storage_share_resource.go) and [candidate claim evidence](../../../sources/claims/files-standard.yaml).
