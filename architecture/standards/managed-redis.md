---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Managed Redis standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Managed Redis.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMR-STD-001 | Must | Use a private endpoint for cache clients. | Public access exposes the cache to connections outside the workload boundary. | Resolve the cache name from the application network. Confirm the connection uses the approved endpoint. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/redis/private-link) |
| AMR-STD-002 | Must | Disable public network access to the cache. | A public route allows connection attempts from outside the trusted network. | Inspect the access setting. Confirm that an external connection fails while a private client succeeds. | `false`<br>Input `public_network_access`<br>Our choice: Keep the data path inside approved networks. | For essential public access, record a GR-001 exception with safeguards, approver and expiry. | [Our choice](https://learn.microsoft.com/en-us/azure/redis/secure-azure-managed-redis) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMR-STD-003 | Must | Use Entra ID for cache access. | Shared keys conceal which workload made a request. | Inspect data access assignments. Test access with an authorised identity and a denied identity. | None | For a client without token support, require a time-limited GR-002 exception and a rotated, protected credential. | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/redis/secure-azure-managed-redis) |
| AMR-STD-004 | Must | Disable access key authentication after migrating all clients.<br>Applies when: All clients can authenticate with Entra ID. | An unused key can still grant access. | Inspect the setting. Check client reconnection after the change disconnects active sessions. | `false`<br>Input `access_keys_enabled`<br>Our choice: Remove a reusable secret once clients can use tokens. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/redis/secure-azure-managed-redis) |
| AMR-STD-005 | Must | Test token renewal on long-lived cache connections.<br>Applies when: The client authenticates with Entra ID. | Expired credentials can disrupt the application without a cache failure. | Run a client across token expiry. Confirm successful commands on the renewed session. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/redis/entra-for-authentication) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMR-STD-006 | Must | Require Transport Layer Security (TLS) for cache connections. | Unencrypted sessions can expose cached values. | Check encrypted mode, certificate validation and rejection of an unencrypted client. | `true`<br>Input `encrypted_connections`<br>Our choice: Keep cached content private in transit. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/redis/tls-configuration) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMR-STD-007 | Must | Enable high availability for the cache. | A single node failure can interrupt the entire workload. | Inspect the instance setting and the failover test for client reconnection. | `true`<br>Input `high_availability`<br>Our choice: Keep a replica available during a node failure. | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/reliability/reliability-managed-redis) |
| AMR-STD-008 | Must | Limit fallback requests to the capacity of the source system.<br>Applies when: The application reads through to a source system. | A cold cache can overload the database. | Simulate an empty cache. Confirm the source stays within its tested load limit. | None | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-managed-redis) |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMR-STD-009 | Must | Test recovery from an independent source after cache corruption. | Persistence can preserve the corruption. | Check a rebuild from authoritative data or a separate export against the agreed recovery targets. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/redis/how-to-persistence) |
| AMR-STD-010 | Must | Reject export designs without an authorised storage path.<br>Applies when: Recovery relies on the native export function. | Storage network restrictions can block the only planned recovery method. | Check a successful export and import. Require an approved GR-001 exception for any public path. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/redis/how-to-import-export-data) |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMR-STD-011 | Must | Alert on sustained memory pressure before writes fail. | Evictions or rejected writes can break sessions. | Inject representative traffic. Confirm the alert reaches the operator at the agreed threshold. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMR-STD-012 | Must | Alert on changes to access key authentication. | An unexpected change can restore access through a shared secret. | Trace a test configuration change to a named responder. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMR-STD-013 | Must | Choose an eviction policy that preserves the workload’s data loss limits. | Removing active sessions can interrupt customer transactions. | Inspect the policy and expiry rules. Exercise both eviction and write rejection under load. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/redis/best-practices-memory-management) |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMR-STD-014 | Must | Protect existing data before joining an active geo-replication group.<br>Applies when: An existing instance will join a replication group. | The join clears data from the instance being added. | Check a recoverable copy and an approved cutover record before the join. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/reliability/reliability-managed-redis) |
| AMR-STD-015 | Must | Test the client against the intended clustering policy before replacement. | A driver might not route multi-key operations correctly. | Replay the application commands against a test instance with the proposed policy. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| AMR-STD-016 | Should | Review cache size against peak working data and request latency. | An oversized instance can cost more without improving response time. | Compare a peak-load sample and measured memory headroom with the proposed tier price. | None | Record why | Our choice |
| AMR-STD-017 | Must | Tag each taggable cache resource at creation under GR-003. | Missing tags leave costs without an accountable owner. | Check cost_centre, owner, environment and data_classification against approved values. Check the allocation record for untaggable items. | None | Approved exception only | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| AMR-STD-001 | [managed-redis](../../infra/terraform/modules/data/managed-redis) | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/managed-redis/tests/baseline.tftest.hcl) | No end-to-end network test for this path. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| AMR-STD-002 | [managed-redis](../../infra/terraform/modules/data/managed-redis) | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/managed-redis/tests/baseline.tftest.hcl) | No end-to-end network test for this path. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| AMR-STD-003 | You set it | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md) | For fallback credentials, record GR-004 approval and expiry, GR-006 storage and rotation, and GR-002 transport controls. Test authorised access and denial after revocation. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| AMR-STD-004 | [managed-redis](../../infra/terraform/modules/data/managed-redis) | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/managed-redis/tests/baseline.tftest.hcl) | No effective access test for this role. | [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| AMR-STD-005 | You set it | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md) | No effective access test for this role. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [RE:08](https://learn.microsoft.com/en-us/azure/well-architected/reliability/reliability-test) |
| AMR-STD-006 | [managed-redis](../../infra/terraform/modules/data/managed-redis) | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/managed-redis/tests/baseline.tftest.hcl) | No verification of the deployed encryption configuration. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| AMR-STD-007 | [managed-redis](../../infra/terraform/modules/data/managed-redis) | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/managed-redis/tests/baseline.tftest.hcl) | No workload failure drill recorded. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| AMR-STD-008 | You set it | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md) | No workload failure drill recorded. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| AMR-STD-009 | You set it | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md) | No recovery evidence for this workload. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| AMR-STD-010 | You set it | Not checked | None | No recovery evidence for this workload. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| AMR-STD-011 | You set it | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md) | No test of the alert route for this signal. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| AMR-STD-012 | You set it | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md) | No evidence of threat detection for this resource. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats), [OE:08](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/incident-response) |
| AMR-STD-013 | You set it | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md) | No automated lifecycle check for this resource. | [PE:08](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/optimize-data-performance), [RE:03](https://learn.microsoft.com/en-us/azure/well-architected/reliability/failure-mode-analysis) |
| AMR-STD-014 | You set it | Not checked | None | No change rehearsal for this configuration. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| AMR-STD-015 | You set it | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md) | No change rehearsal for this configuration. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments), [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test) |
| AMR-STD-016 | You set it | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md) | No measured cost record for this deployment. | [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning) |
| AMR-STD-017 | [managed-redis](../../infra/terraform/modules/data/managed-redis) | Not checked | [managed-redis-operations.md](../../architecture/runbooks/managed-redis-operations.md), [baseline.tftest.hcl](../../infra/terraform/modules/data/managed-redis/tests/baseline.tftest.hcl) | No check confirms approved values against the adopter’s catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 7 |
| Security | 8 |
| Cost Optimization | 2 |
| Operational Excellence | 4 |
| Performance Efficiency | 5 |
