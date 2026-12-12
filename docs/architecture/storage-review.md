# Storage and cache architecture review

Reviewed 12 December 2026 against [the starting revision](https://github.com/marmigrace/az-aac/tree/a3caf17) for [issue 174](https://github.com/marmigrace/az-aac/issues/174).

The main risk is losing data during recovery. A successful mount, a healthy replica or a completed deployment tells you little about which data survived. Before cutover, compare the recovered data and permissions with a known sample. Record the recovery time and the age of the newest recovered write against the workload targets.

## Findings and next checks

Follow each service link for the design decisions, Microsoft Learn references and Well-Architected Framework assessment. The last column describes work still to do in a test environment.

| Batch and design | What changed | What to prove before relying on the design |
| --- | --- | --- |
| 14 · [Blob Storage][blob] | Mapped all 11 requirements to the pattern. Clarified the scope of the delete lock and when old versions expire. | Test permitted and denied reads, check the lock target and restore a deleted container and blob. |
| 14 · [Data Lake Storage Gen2][lake] | A hierarchical namespace conflicts with mandatory versioning under BLOB-STD-010. The standard has no routine exception for this case. | Resolve the conflict before adoption. Test both Blob and DFS endpoints and compare restored access control lists. |
| 14 · [Azure Files][files] | Separated SMB and NFS access and recovery for classic shares. | Check permissions after recovery. Prove the backup tier supports the share or restore from an independent copy. Recheck protection after failover. |
| 15 · [Azure NetApp Files][netapp] | Identified overwrite risks in single-file restore and data loss during reverse resynchronisation. | Recover to an isolated target, compare files and confirm which replica holds the latest writes before reversing direction. |
| 15 · [Managed Disks][disk] | Separated VM attachment from disk transfer access and clarified backup limits for AKS. | Check transfer restrictions independently of attachment. Time a restore and verify application consistency. |
| 15 · [Elastic SAN][san] | A local volume snapshot shares the source volume's fate. Added checks for zone support and lock conflicts. | Restore an independent copy without using the source. Confirm migration options before committing to a generation change. |
| 16 · [Container Storage][container] | Distinguished ephemeral storage from persistent Elastic SAN volumes in version 2.x. | Restore persistent data to a new claim and verify it from an isolated pod. Rebuild ephemeral data separately. |
| 16 · [Managed Lustre][lustre] | Added a check for completed export before deleting the file system. | Read the exported data independently and compare it with the source. Resolve the versioning conflict if the backing account uses a hierarchical namespace. |
| 16 · [Managed Redis][redis] | Separated cold reload from import and export. Identified the Shared Key conflict with GR-001 and BLOB-STD-002. | Test client access to shard ports and measure source load during a cold restart. Resolve the control conflict before using the affected transfer path. |

## Documentation coverage

Each design scored **60/100 before and 80/100 after** on the same ten binary checks. This measures what a reader can inspect. It does not grade service reliability.

- All nine already had sections for requirements, threats, Well-Architected trade-offs, deployment controls, validation and open decisions. Each section earns 10 points.
- Each now has a linked native draw.io example and a matching embedded SVG, worth 10 points each. Existing Mermaid views remain available.
- The remaining 20 points require a linked live access test result and a linked recovery result for the proposed configuration, worth 10 points each. Neither was established for any of these designs.

## Evidence limits

The [Blob pattern](../../architecture/patterns/data/blob-standard.md) has a Terraform example, mock tests and partial policy coverage. A plan check can find a lock in the module without proving that the lock protects the intended account. The other eight designs cannot inherit deployment evidence from that example.

The review sampled claims that affect deployment, access and recovery. The historical network FAQ for Blob claim C23 remains unverified. Do not assume an in-place rollback for Elastic SAN Next Generation. Confirm the supported migration path before moving data.

[blob]: ../../architecture/reference-architectures/data/azure-blob-storage-platform.md
[lake]: ../../architecture/reference-architectures/data/azure-data-lake-storage-gen2-platform.md
[files]: ../../architecture/reference-architectures/data/azure-files-platform.md
[netapp]: ../../architecture/reference-architectures/data/azure-netapp-files-platform.md
[disk]: ../../architecture/reference-architectures/data/azure-managed-disks-platform.md
[san]: ../../architecture/reference-architectures/data/azure-elastic-san-platform.md
[container]: ../../architecture/reference-architectures/data/azure-container-storage-platform.md
[lustre]: ../../architecture/reference-architectures/data/azure-managed-lustre-platform.md
[redis]: ../../architecture/reference-architectures/data/azure-managed-redis-platform.md
