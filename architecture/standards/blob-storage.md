# Blob Storage standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

If you provision Blob Storage, it must meet every line below. To differ, record an exception your organisation approves. **Set by** says what applies the line for you. **Not checked** means nothing stops you getting it wrong.

| ID | You must | Unless | Set by | Checked by | Source | WAF |
| --- | --- | --- | --- | --- | --- | --- |
| BLOB-STD-001 | Turn off public network access and connect through a private endpoint. | Outside clients, or a trusted Azure service such as diagnostic settings, need access, approved as a GR-001 exception. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| BLOB-STD-002 | Disallow Shared Key and anonymous access, so clients authorise with Microsoft Entra ID. | Shared Key only: a client cannot use Entra ID, approved as a time-limited exception. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| BLOB-STD-003 | Require secure transfer and a minimum of TLS 1.2. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage) | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| BLOB-STD-004 | Use zone-redundant storage (ZRS or GZRS). | The region has no availability zones, the data needs the archive tier, or the zone risk is accepted. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/storage/common/storage-redundancy) | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| BLOB-STD-005 | Turn on blob and container soft delete with at least seven days of retention. | Blob soft delete only: a separate account holds often overwritten data. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-blob-storage) | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| BLOB-STD-006 | Apply a CanNotDelete lock to the storage account. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/storage/blobs/security-recommendations) | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| BLOB-STD-007 | Send blob service logs to a monitored destination with a diagnostic setting. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/storage/blobs/monitor-blob-storage) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| BLOB-STD-008 | Tag the storage account with non-blank cost_centre, owner, environment and data_classification (repository tag keys). | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| BLOB-STD-009 | Disallow cross-tenant object replication. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/storage/blobs/security-recommendations) | [SE:04](https://learn.microsoft.com/en-us/azure/well-architected/security/segmentation) |
| BLOB-STD-010 | Turn on blob versioning, with a lifecycle rule that deletes old versions. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/storage/blobs/versioning-overview) | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [CO:10](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-data-costs) |
| BLOB-STD-011 | Turn on Microsoft Defender for Storage. | A non-production environment, where the security owner accepts the risk. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-storage-introduction) | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 4 |
| Security | 6 |
| Cost Optimization | 2 |
| Operational Excellence | 1 |
| Performance Efficiency | No line |
