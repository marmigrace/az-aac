---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Data Explorer standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Data Explorer.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADX-STD-002 | Must | Use private endpoints for cluster access. | A private query path alone can leave ingestion exposed or unreachable. | Resolve both query and ingestion names from client networks and test both paths against approved private addresses. | `true`<br>Input `private_endpoint_enabled`<br>Our choice: Cover query and ingestion paths. | Record any GR-001 exception with compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Our choice](https://learn.microsoft.com/en-us/azure/data-explorer/security-network-private-endpoint) |
| ADX-STD-003 | Must | Disable public network access on the cluster. | Public entry points can bypass client network controls. | Inspect network settings and confirm a request from an unapproved public network fails. | `false`<br>Input `public_network_access`<br>Our choice: Close the alternative path. | Record any GR-001 exception with compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Our choice](https://learn.microsoft.com/en-us/azure/data-explorer/security-network-private-endpoint) |
| ADX-STD-004 | Must | Limit outbound cluster connections to approved destinations. | An external table could transfer data to an unauthorised destination. | Check one restriction method is active. Test a permitted connection and an unapproved destination with non-sensitive data. | `true`<br>Input `restrict_outbound_access`<br>Our choice: Constrain external tables and remote connections. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/data-explorer/security-network-restrict-outbound-access) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADX-STD-005 | Must | Limit external tenant trust to individually approved tenants. | Unbounded trust widens the set of identities eligible to authenticate. | Compare trustedExternalTenants with approved tenant records. Reject wildcard entries and test an unapproved tenant. | Empty list<br>Input `trusted_external_tenants`<br>Our choice: Start with identities from the cluster tenant only. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/data-explorer/cross-tenant-query-and-commands) |
| ADX-STD-006 | Must | Separate database readers from ingestion and administrative roles. | A shared privileged identity could change data it only needs to read. | Compare effective grants with duties and confirm a reader cannot ingest or alter a table. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADX-STD-007 | Must | Enable cluster disk encryption for the hot cache. | Cache files can expose data even when durable storage uses encryption. | Check the selected machine size supports disk encryption and inspect the active cluster setting. | `true`<br>Input `disk_encryption`<br>Our choice: Protect cached copies on cluster nodes. | Record any GR-002 exception with affected data, compensating controls, an approver and an expiry date. Obtain a matching check skip where enforced. | [Our choice](https://learn.microsoft.com/en-us/azure/data-explorer/cluster-encryption-overview) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADX-STD-008 | Must | Enable availability zone support for zone-critical ingestion.<br>Applies when: The target region supports zones and ingestion must survive a zone outage. | A single-zone interruption can stall the ingestion pipeline. | Check deployed zone placement and confirm clients can resume ingestion after a simulated zone loss. | `true`<br>Input `zone_redundancy`<br>Our choice: Spread compute and persistent storage across zones. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/reliability/reliability-data-explorer) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADX-STD-009 | Must | Rehearse recovery of retained data and database definitions. | Recreating a cluster without mappings can leave incoming records unreadable. | Restore definitions and replay from a protected source. Compare record counts, query results and elapsed time against the recovery targets. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADX-STD-010 | Must | Alert on ingestion delay beyond [your: data freshness target]. | Queries can succeed against obsolete data. | Delay a test event and verify the alert names the affected connection and destination. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADX-STD-011 | Must | Collect restricted audit logs for commands and queries. | An unauthorised export or permission change can otherwise go undetected. | Find a known command and query in the retained logs. Verify access is limited to the approved review roles. | `Command`, `Query`<br>Input `audit_activity`<br>Our choice: Retain evidence for access and change investigations. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/data-explorer/monitor-data-explorer) |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADX-STD-012 | Must | Protect the cluster with a management lock. | Accidental deletion can interrupt every database on the cluster. | Inspect inherited and direct locks. For Terraform management, check a read-only lock and a controlled unlock procedure for updates. | `CanNotDelete`<br>Input `cluster_lock`<br>Our choice: Protect the cluster against deletion. Use ReadOnly for Terraform-managed clusters. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/data-explorer/manage-cluster-locks) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADX-STD-001 | Must | Require explicit approval before issuing a purge or soft delete command. | Neither command can be undone through retention recovery. | Compare the target database, affected record count and deletion predicate with the signed data owner request before execution. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/kusto/management/retention-policy) |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ADX-STD-013 | Should | Choose the hot cache window from measured query demand. | Caching rarely queried data can inflate compute costs. | Compare representative query latency and cost across candidate cache windows while keeping retention fixed. | None | Record why | Our choice |
| ADX-STD-014 | Must | Tag each eligible cluster at creation under GR-003. | Missing ownership obscures analytics costs. | Check cost_centre, owner, environment and data_classification against approved values. Map any untaggable costs to their owner. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| ADX-STD-001 | You set it | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md) | No destructive command approval check exists. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| ADX-STD-002 | [data-explorer](../../infra/terraform/modules/data/data-explorer) | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl) | No end-to-end connectivity test exists. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ADX-STD-003 | [data-explorer](../../infra/terraform/modules/data/data-explorer) | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl) | No public access denial test exists. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ADX-STD-004 | [data-explorer](../../infra/terraform/modules/data/data-explorer) | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl) | No outbound access test exists. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ADX-STD-005 | [data-explorer](../../infra/terraform/modules/data/data-explorer) | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl) | No cross-tenant denial test exists. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ADX-STD-006 | You set it | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md) | No database role test exists. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ADX-STD-007 | [data-explorer](../../infra/terraform/modules/data/data-explorer) | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl) | Check encryption on the deployed cluster and confirm support for the selected machine size. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ADX-STD-008 | [data-explorer](../../infra/terraform/modules/data/data-explorer) | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl) | No zone recovery test exists. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| ADX-STD-009 | You set it | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md) | No replay test exists. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ADX-STD-010 | You set it | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md) | No ingestion delay alert has been tested. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| ADX-STD-011 | You set it | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md) | No audit event or access test exists. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| ADX-STD-012 | [data-explorer](../../infra/terraform/modules/data/data-explorer) | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl) | Rehearse controlled unlock, maintenance and restoration of the read-only lock. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| ADX-STD-013 | You set it | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md) | No cache sizing comparison exists. | [CO:10](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-data-costs), [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test) |
| ADX-STD-014 | [data-explorer](../../infra/terraform/modules/data/data-explorer) | Not checked | [data-explorer-operations.md](../../architecture/runbooks/data-explorer-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/data-explorer/tests/baseline.tftest.hcl) | No cost report ties analytics charges to approved tag values. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 4 |
| Security | 8 |
| Cost Optimization | 2 |
| Operational Excellence | 3 |
| Performance Efficiency | 1 |
