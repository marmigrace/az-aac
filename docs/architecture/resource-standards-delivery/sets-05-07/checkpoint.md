# Resource standards review for Sets 5 to 7

The draft now covers all 74 entries in the [catalogue](../../../../architecture/standards/README.md).
The owner still needs to review the proposed requirements. Three storage decisions can block adoption.

| Where | Decision before use |
| --- | --- |
| [Data Lake Storage](../../../../architecture/standards/data-lake-storage.md), ADLS-STD-009 | Stop adoption. A hierarchical namespace rules out versioning. [BLOB-STD-010](../../../../architecture/standards/blob-storage.md) requires it without an exception. Resolve the requirement and test recovery after an overwrite. |
| [Elastic SAN](../../../../architecture/standards/elastic-san.md), ESAN-STD-006 | The standard iSCSI path lacks transport encryption. Obtain a GR-002 exception with compensating controls or select different storage. This also affects [Container Storage](../../../../architecture/standards/container-storage.md), ACST-STD-007. |
| [Managed Lustre](../../../../architecture/standards/managed-lustre.md), AMLFS-STD-005 | Blob integration needs Shared Key. Obtain a time-limited BLOB-STD-002 exception before enabling it. Keep anonymous access off. |

## What changed

[Issue #205](https://github.com/marmigrace/az-aac/issues/205) adds 24 version 2 standards directly to the catalogue.
[PR #204](https://github.com/marmigrace/az-aac/pull/204) supplies the seven [Set 4 standards](../../resource-standards-set-04-review.md) from [issue #198](https://github.com/marmigrace/az-aac/issues/198).
This work builds on Set 4 at `a630c6e`, which includes main at `4405161` and the 20 standards from PR #203.

| Set | Batches | Standards | Must | Should | Defaults | Quoted claims |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 4 | RS-07 and RS-08 | 7 | 103 | 9 | 7 | 36 |
| 5 | RS-09 and RS-10 | 8 | 140 | 9 | 33 | 66 |
| 6 | RS-11 and RS-12 | 8 | 139 | 7 | 38 | 91 |
| 7 | RS-13 and RS-14 | 8 | 111 | 9 | 33 | 57 |
| Sets 5 to 7 | RS-09 to RS-14 | 24 | 390 | 25 | 104 | 214 |
| Sets 4 to 7 | RS-07 to RS-14 | 31 | 493 | 34 | 111 | 250 |

The [resource register](../../../../architecture/resource-coverage.yaml) retains the existing priorities, kit links and deployment records.
Each affected reference architecture links to its standard. Each standard has a matching facts file in [the claims directory](../../../../sources/claims/).
The [source register](../../../../sources/registry.yaml) keeps all 13 approvals and adds 20 candidate pages to the 50-standard base.

## Scope for review

| Batch | Standards | What to check before adoption |
| --- | --- | --- |
| RS-09 | [App Service](../../../../architecture/standards/app-service.md), [Functions](../../../../architecture/standards/functions.md), [Container Instances](../../../../architecture/standards/container-instances.md), [GitHub Container Registry](../../../../architecture/standards/github-container-registry.md) | Check each hosting plan, trigger dependency and persistent data path. GitHub package controls apply to the external registry. Public package visibility cannot be reversed. |
| RS-10 | [Event Grid](../../../../architecture/standards/event-grid.md), [API Center](../../../../architecture/standards/api-center.md), [App Configuration](../../../../architecture/standards/app-configuration.md), [Application communication](../../../../architecture/standards/application-communication.md) | Separate push and pull routes. Preserve synchronised definitions before removing an API source. Test configuration rollback, device registration, callback identity and group access. |
| RS-11 | [MySQL](../../../../architecture/standards/mysql.md), [Managed Redis](../../../../architecture/standards/managed-redis.md), [Database Migration Service](../../../../architecture/standards/database-migration-service.md), [SQL Server and Oracle on VMs](../../../../architecture/standards/database-engines-on-vms.md) | Check the engine, client and migration mode. Identify the last reversible cutover step and recover committed transactions independently of the host. |
| RS-12 | [Azure Files](../../../../architecture/standards/azure-files.md), [Data Lake Storage](../../../../architecture/standards/data-lake-storage.md), [Managed Disks](../../../../architecture/standards/managed-disks.md), [Elastic SAN](../../../../architecture/standards/elastic-san.md) | Azure Files covers classic shares under `Microsoft.Storage`. Assess `Microsoft.FileShares` separately. Check recovery boundaries for shares, directories, snapshots and volumes. |
| RS-13 | [Container Storage](../../../../architecture/standards/container-storage.md), [NetApp Files](../../../../architecture/standards/netapp-files.md), [Managed Lustre](../../../../architecture/standards/managed-lustre.md), [Data Explorer](../../../../architecture/standards/data-explorer.md) | Check node loss, volume reversion, export of permissions and data purge. Keep recoverable copies outside the relevant deletion boundary. |
| RS-14 | [Virtual Machines](../../../../architecture/standards/virtual-machines.md), [VM Scale Sets](../../../../architecture/standards/vm-scale-sets.md), [VM Image Builder](../../../../architecture/standards/vm-image-builder.md), [Arc-enabled servers](../../../../architecture/standards/arc-enabled-servers.md) | Check disk deletion settings, scale-in, image rollback and local access to the Arc machine identity. Plan migration from Azure Disk Encryption. |

## Review findings and repairs

Three authors worked on separate sets. They cross-checked hosting, messaging, database and compute requirements against primary sources and the affected designs.
A separate reviewer checked the combined change for scope conflicts and unsupported implementation claims.

- The integration review added restrictions on protected device registrations, Web PubSub callbacks and client group rights. It also clarified external registry credentials.
- The data review corrected the database recovery alert, a duplicate default input, secure transfer wording and the hierarchical namespace overwrite risk.
- The compute review clarified the Arc local account boundary and preserved separate build subnets when routing exceptions apply.
- The final review made the Azure Files resource model visible in the generated standard. It also distinguished the original Set 4 checkpoint from this combined review.

Set 4 supplied the 16 reviewed [Private Link](../../../../architecture/patterns/networking/privatelink-standard.md) mappings. They are unchanged here.
An independent reviewer checked all 20 [Event Grid](../../../../architecture/patterns/integration/event-grid-event-distribution.md) mappings against the standard and supporting code before recording the wording review.
The mappings assign design and operating tasks. Neither pattern has a working deployment or end-to-end control evidence here.

## Validation and engineering handover

- The native standards and coverage generators rebuilt the pages, counts and charts. The standards, coverage, link, safety, pattern, traceability and documentation checks passed.
- The live claims checker matched the quotations and checked the displayed Microsoft Learn links for all 31 standards. The authors checked GitHub package claims against GitHub Docs.
- The local Terraform provider could not open its Unix socket. Use the validation run on the PR revision for the complete suite. No check or workflow changed.
- The repository still lists four pending pattern reviews and two pending module checks. The review workflow dropdown lists old Key Vault items.
- Six Azure Files and Data Lake rows trace to partial account checks. Verify the actual provider, child resources, approved tag values and client results. No new module, policy, runbook or Azure test result accompanies this change.

The [coverage view](../../../../COVERAGE.md) distinguishes written guidance from implementation.
RS-20 remains open. The independent checks sampled product behaviour and control coverage.
The full comparison with applicable service guides and security baselines, engineering evidence and owner decisions remains outstanding.
No final assurance score has been assigned.

## Optional edits for owner review

1. Shorten repeated gap text if each row still names the missing test. This saves space but could hide a specific evidence gap.
2. Consolidate repeated tag text only if readers can still identify the affected child resources. A single generic statement could obscure their scope.

Both proposals remain unapplied.
