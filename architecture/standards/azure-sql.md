---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure SQL (incl. Managed Instance) standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

If you provision Azure SQL (incl. Managed Instance), it must meet every line below. To differ, record an exception your organisation approves. **Set by** says what applies the line for you. **Not checked** means nothing stops you getting it wrong.

| ID | You must | Unless | Set by | Checked by | Source | WAF |
| --- | --- | --- | --- | --- | --- | --- |
| SQL-STD-001 | Keep access private. SQL Database: public access off, private endpoint, private DNS. Managed Instance: public endpoint off, NSG inbound from named sources only, keeping service-aided rules. | An approved GR-001 exception allows public access from named addresses only (NSG rules on Managed Instance), never through the Allow Azure services (0.0.0.0) rule. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/azure-sql/database/private-endpoint-overview) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| SQL-STD-003 | Use Microsoft Entra-only authentication on the logical server or managed instance, with SQL authentication turned off. | A client or required feature (for example elastic jobs or transactional replication) cannot work with Entra-only authentication. Use SQL authentication under an approved exception. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-sql-database) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| SQL-STD-013 | Give application identities no server administrator, Microsoft Entra admin or db_owner rights (applying this to SQL Database is a repository choice). | An approved exception names the identity and the reason. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-sql-managed-instance) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| SQL-STD-004 | Set the SQL Database minimum TLS version to 1.2 or later after testing clients; it cannot return to the default. Managed Instance already enforces 1.2. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/azure-sql/database/connectivity-settings) | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| SQL-STD-005 | Keep transparent data encryption on for every user database, including older and restored ones. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/azure-sql/database/transparent-data-encryption-tde-overview) | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| SQL-STD-006 | Turn on SQL auditing for every database, and diagnostic settings for database and instance logs and metrics, each sent to a destination your organisation approves. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/azure-sql/database/security-best-practice) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| SQL-STD-007 | Turn on Defender for SQL for every server and instance (Microsoft advises subscription level), with vulnerability assessment and alerts sent to a named security recipient. | A non-production environment, where the security owner accepts the risk. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/azure-sql/database/azure-defender-for-sql) | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| SQL-STD-008 | Alert a named owner on failed connections (SQL Database), Resource Health (Managed Instance), storage use, any failover group lag and lost TDE key access (partly repository choice). | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-sql-database) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| SQL-STD-009 | Use a tier with zone redundancy and turn it on (Hyperscale: at creation, with an HA replica); Hyperscale and Managed Instance need ZRS or GZRS backups (on all: repository choice). | The region, its capacity or hardware cannot provide it, or the business owner records that recovery targets allow loss of a zone. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-sql-database) | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| SQL-STD-010 | Record RPO, RTO and retention per database; set PITR, backup redundancy and long-term retention (or none) to match; time a restore before go-live and at the data owner's interval (repository choice). | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/azure-sql/database/automated-backups-overview) | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics), [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| SQL-STD-011 | Put a CanNotDelete lock on each production logical server and managed instance (repository choice). | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources) | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| SQL-STD-012 | Tag the server, databases, pools, instance and private endpoint with cost_centre, owner, environment and data_classification (repository tag keys). | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/tag-resources) | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 4 |
| Security | 8 |
| Cost Optimization | 1 |
| Operational Excellence | 2 |
| Performance Efficiency | No line |

## Also advised by Microsoft

Source: [Microsoft guidance](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-sql-database).
Also used: <https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-sql-managed-instance>.
Also used: <https://learn.microsoft.com/en-us/azure/reliability/reliability-sql-database>.
Also used: <https://learn.microsoft.com/en-us/azure/reliability/reliability-sql-managed-instance>.
Also used: <https://learn.microsoft.com/en-us/security/benchmark/azure/baselines/azure-sql-security-baseline>.
Also used: <https://learn.microsoft.com/en-us/azure/azure-sql/database/security-best-practice>.
Also used: <https://learn.microsoft.com/en-us/azure/azure-sql/managed-instance/minimal-tls-version-configure>.
Summaries are in our words; read the source before relying on a row.

154 recommendations: 0 in code, 71 for you to do, 83 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

### Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| SQL-MS-001 | Both: Learn the product guidance on business continuity, high availability and automated backups. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). The architecture asks for these to be verified and does not link the pages. |
| SQL-MS-002 | SQL Database: Use Business Critical for critical workloads, or Hyperscale for strict recovery targets; review the tier when connection limits are reached. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Tier selection is left to you. Connection limits are not discussed. |
| SQL-MS-003 | SQL Database: Add redundancy with active geo-replication, failover groups and zone redundancy. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Failure scenarios and options are yours. See SQL-STD-009 for zones. |
| SQL-MS-004 | Both: Use geo-restore for outages and point-in-time restore, with backup immutability, for errors and attacks. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Restore testing is advised. Immutability is not discussed. Up to 7 days of point-in-time backups are immutable by default. Locking the full retention period is preview and permanent, is not available for Hyperscale, and on Managed Instance needs the Always-up-to-date or SQL Server 2025 update policy. The SQL Database backup overview still says point-in-time immutability is not supported. |
| SQL-MS-005 | SQL Database: Monitor health, use sys.event_log for connection failures and deadlocks, and alert on failed connections. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Monitoring is a platform duty; signals and alerts are not defined. See SQL-STD-008. |
| SQL-MS-006 | SQL Database: Isolate client connection pools by function. | Not covered | Client code is not covered. |
| SQL-MS-007 | SQL Database: Add retry and backoff logic in applications. | Not covered | Client code is not covered. |
| SQL-MS-008 | SQL Database: Shard data across databases to isolate faults. | Not covered | Sharding is not discussed. |
| SQL-MS-009 | SQL Database: Back up customer-managed TDE keys. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Key ownership and key recovery tests are listed as gaps to close. |
| SQL-MS-010 | Managed Instance: Review quotas, limits and known issues before design. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Subnet and feature constraints are listed; quotas and known issues are not. |
| SQL-MS-011 | Managed Instance: Analyse likely failures: long management operations, failover group seeding and shared subnets. | Not covered | No failure mode analysis exists. |
| SQL-MS-012 | Managed Instance: Plan scaling and subnet headroom around management operations that take hours. | Not covered | Only the minimum subnet size is given; durations and headroom are not. |
| SQL-MS-013 | Managed Instance: Alert on instance health, management operations, backup completion and replication lag. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Signals, thresholds and routing are not defined. See SQL-STD-008. |
| SQL-MS-014 | Managed Instance: Build application resilience for failovers, DNS changes and cold caches. | Not covered | Client code is not covered. |
| SQL-MS-015 | Managed Instance: Design recovery with failover groups and synchronise logins, jobs and settings that do not replicate. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Failover groups or geo-restore are advised; synchronising system objects is not covered. |
| SQL-MS-135 | Managed Instance: Build redundancy through zone distribution and appropriate tier selection. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Local redundancy is the default; zone and tier choice are yours. See SQL-STD-009. |
| SQL-MS-016 | SQL Database: Create a readable secondary in another region with active geo-replication. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Regional recovery is not designed; secondaries are yours. |
| SQL-MS-017 | SQL Database: Use failover groups and their listener endpoints for geo-failover. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Regional recovery is not designed. |
| SQL-MS-018 | Both: Turn on zone redundancy, after checking tier eligibility. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Local redundancy is the Managed Instance default. No code sets zone redundancy. |
| SQL-MS-019 | SQL Database: Retry transient errors with backoff. | Not covered | Client code is not covered. |
| SQL-MS-020 | Both: Configure point-in-time, geo-redundant and long-term backups and enable backup immutability. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Long-term retention is advised for SQL Database. Immutability is not discussed. Up to 7 days of point-in-time backups are immutable by default. Locking the full retention period is preview and permanent, is not available for Hyperscale, and on Managed Instance needs the Always-up-to-date or SQL Server 2025 update policy. The SQL Database backup overview still says point-in-time immutability is not supported. |
| SQL-MS-021 | SQL Database: Back up your own encryption keys and manage rotation. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Key lifecycle and recovery are yours and unverified. |
| SQL-MS-022 | Managed Instance: Size the delegated subnet for future growth. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). The architecture gives the minimum of 32 addresses only. |
| SQL-MS-023 | Managed Instance: Set alerts for availability, replication lag, backup health and storage use. | Not covered | No alert rules or thresholds exist. |
| SQL-MS-024 | Managed Instance: Retry with exponential backoff that allows for failover and DNS switching. | Not covered | Client code is not covered. |
| SQL-MS-025 | Managed Instance: Set maintenance windows, staggered across failover group pairs. | Not covered | Maintenance windows are not discussed. |
| SQL-MS-026 | Managed Instance: Use failover groups with a customer-managed policy to a paired region. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Failover groups are named as an option; policy, DNS zone and peering are not designed. |
| SQL-MS-027 | Managed Instance: Use geo-redundant backup storage and long-term retention. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Geo-restore is named as an option. Retention values are yours. See SQL-STD-010. |
| SQL-MS-028 | Managed Instance: Where recovery needs a new instance, include its provisioning time in the recovery time objective; run test restores. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Restore tests are advised; creation time and runbooks are missing. The guide says point-in-time restore goes to a new instance; the restore page says the same instance is the default. |
| SQL-MS-136 | SQL Database: Use soft delete retention for logical servers (preview). | Not covered | Preview; do not rely on it, and keep the lock (SQL-STD-011). Restore is blocked while the built-in Entra-only Azure Policy applies. The recovery page still says a deleted server cannot be restored. |
| SQL-MS-137 | SQL Database: For stronger protection, make long-term retention backups immutable. | Not covered | Not discussed. Check what cannot be undone before turning it on. |
| SQL-MS-138 | Both: Use Service Health alerts to learn of zone and region problems. | Not covered | No alert rules exist. |
| SQL-MS-139 | Both: Test region failover and run disaster recovery drills. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). A planned failover drill is described; none has been run. |
| SQL-MS-140 | Both: Test that applications cope with faults and failovers. | Not covered | Client testing is not covered. |
| SQL-MS-141 | SQL Database: Give geo-secondaries the same tier, size, firewall rules and backup redundancy as the primary. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Secondary preparation is outlined; no code. |
| SQL-MS-142 | SQL Database: Consider a standby replica for a secondary that serves no reads or writes. | Not covered | Not assessed for SQL Database. |
| SQL-MS-143 | SQL Database: Set a maintenance window and receive advance notice of planned maintenance. | Not covered | Not discussed. Window support varies by region and tier. |
| SQL-MS-144 | Managed Instance: Use the same update policy on both instances of a failover group. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). The architecture states this. No code. |
| SQL-MS-145 | Managed Instance: Keep customer-managed TDE keys reachable during a region outage. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Secondaries are to be given the same keys; Key Vault recovery is not designed. |

### Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| SQL-MS-029 | Both: Review the Azure security baseline. | Not covered | Its customer actions have rows here. It uses benchmark v1.0 and nothing here has been assessed against it. |
| SQL-MS-030 | SQL Database: Use Microsoft Entra ID and manage sign-ins, firewall, auditing and threat policies at the logical server. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Supported methods, roles and emergency access are unverified. |
| SQL-MS-031 | SQL Database: Encrypt data, using Always Encrypted for highly sensitive columns. | Not covered | Always Encrypted is not discussed. See SQL-STD-005 for encryption at rest. |
| SQL-MS-032 | SQL Database: Segment the network with virtual network rules, firewall rules and a suitable connection policy. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Private paths are preferred; firewall rules and connection policy are not designed. |
| SQL-MS-033 | Managed Instance: Segment with custom server roles, dedicated subnets and separate instances for different security needs. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Isolation boundaries are yours; instance pools and roles are not discussed. |
| SQL-MS-034 | Managed Instance: Plan identities with least privilege and use a user-assigned managed identity for the instance. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Least privilege and managed identity are preferred; no identity catalogue. |
| SQL-MS-035 | Managed Instance: Keep the public endpoint off, delegate the subnet and give it its own route table and NSG. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). The delegated subnet, NSG and route table are described. No code. |
| SQL-MS-036 | Managed Instance: Encrypt at rest, in transit and, where needed, per column. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Encryption and TLS are required by GR-002. Column encryption is not discussed. |
| SQL-MS-037 | Managed Instance: Disable unused features (SQL Agent, linked servers, CLR, xp_cmdshell) and govern with RBAC, locks and Azure Policy. | Not covered | Feature hardening is not discussed. No SQL Azure Policy exists here. See SQL-STD-011. |
| SQL-MS-038 | Managed Instance: Protect secrets and keys with managed identities and Key Vault, and renew audit storage credentials. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Credential rotation tests are listed as absent. |
| SQL-MS-039 | Managed Instance: Audit, including Microsoft Support operations, and use Defender for SQL. | Not covered | Operator auditing and Defender are not in the architecture. See SQL-STD-006 and 007. |
| SQL-MS-040 | SQL Database: Set the minimum TLS version to at least 1.2, and 1.3 where practical. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Test the application driver before setting the minimum TLS version on SQL Database. You cannot restore the original default after setting an explicit version. Verify an actual login and refusal of older clients. Assess Managed Instance separately. GR-002 does not check these settings here. |
| SQL-MS-041 | SQL Database: Consider ledger tables for tamper evidence. | Not covered | Ledger is not discussed. |
| SQL-MS-042 | SQL Database: Use Always Encrypted to keep keys away from the database engine. | Not covered | Not discussed. |
| SQL-MS-043 | SQL Database: Use secure enclaves to widen what Always Encrypted can do. | Not covered | Not discussed. |
| SQL-MS-044 | SQL Database: Use private endpoints so public access can be disabled. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). The architecture sets this as the default where supported. No code or SQL check. |
| SQL-MS-045 | SQL Database: Run SQL vulnerability assessment. | Not covered | Not discussed. |
| SQL-MS-046 | SQL Database: Turn on Advanced Threat Protection. | Not covered | Not in the architecture. SQL-STD-007 requires Defender. |
| SQL-MS-047 | SQL Database: Audit database events and make the audit store immutable. | Not covered | Auditing is not in the architecture. SQL-STD-006 does not require immutability. |
| SQL-MS-048 | Both: Use a user-assigned managed identity as the server or instance identity. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Managed identity is preferred where supported; server identity type is not chosen. |
| SQL-MS-049 | Both: Allow Microsoft Entra authentication only. Managed Instance: first move jobs, linked servers and auditing credentials off SQL sign-ins. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Authentication methods are unverified; the migration step is not covered. See SQL-STD-003. |
| SQL-MS-050 | Managed Instance: Use custom server roles and keep applications off db_owner and admin accounts. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Least privilege is required; roles are not designed. |
| SQL-MS-051 | Managed Instance: Keep the public endpoint off; use private endpoints for other virtual networks. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Stated with an exception route. No code. |
| SQL-MS-052 | Managed Instance: Deny inbound traffic by default on the subnet NSG, keeping the mandatory rules. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). An NSG is listed; rules are not designed. |
| SQL-MS-053 | Managed Instance: Use customer-managed TDE keys with soft delete, purge protection, rotation and a dedicated vault. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Suggested only where a native-backup exit is needed; vault settings are not given. |
| SQL-MS-054 | Managed Instance: Use Defender for SQL and route its alerts to security operations. | Not covered | Not in the architecture. See SQL-STD-007. |
| SQL-MS-055 | Managed Instance: Turn off SQL Agent if unused, and limit job ownership and credentials. | Not covered | Job steps are tested for compatibility only. |
| SQL-MS-056 | Managed Instance: Keep TDE and column master keys in a protected, logged Key Vault. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Key ownership is a listed dependency; vault settings are yours. |
| SQL-MS-057 | Managed Instance: Audit sign-ins and queries to immutable storage and Log Analytics, with operator auditing. | Not covered | Not in the architecture. SQL-STD-006 requires auditing only. |
| SQL-MS-058 | Managed Instance: Send audit events to Log Analytics and alert on suspicious patterns. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Telemetry is routed to an external monitoring capability; queries and alerts are missing. |
| SQL-MS-146 | Both: Discover and classify sensitive data. | Not covered | Consumers supply classification; data discovery in the database is not discussed. |
| SQL-MS-147 | Both: Apply Microsoft Entra Conditional Access to database sign-ins. | Not covered | Not discussed. |
| SQL-MS-148 | Both: Use Customer Lockbox to approve Microsoft support access to data. | Not covered | Not discussed. |
| SQL-MS-149 | Both: Have applications use managed identities. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Preferred where supported; no identity catalogue. |
| SQL-MS-150 | SQL Database: Use customer-managed TDE keys where regulation requires them. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). The architecture says when to use one; key lifecycle is untested. |
| SQL-MS-151 | Both: Audit and enforce configuration with Azure Policy. | Not covered | No SQL Azure Policy exists here. |
| SQL-MS-152 | SQL Database: Turn on resource logs. | Not covered | No diagnostic settings are defined. See SQL-STD-006. |
| SQL-MS-153 | Both: Grant Microsoft Entra access through groups. | Not covered | Group design is not covered. |
| SQL-MS-154 | Managed Instance: Choose the update policy knowingly; it controls patch cadence. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). The architecture says to set it explicitly in templates because defaults differ and upward changes are permanent. No code. |

### Cost Optimization

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| SQL-MS-059 | SQL Database: Use the cost management guidance to choose a billing model. | Not covered | Billing models are not assessed. |
| SQL-MS-060 | SQL Database: Estimate initial cost with the pricing calculator. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Cost items are named; no estimate exists. |
| SQL-MS-061 | SQL Database: Choose a fitting tier, considering serverless, Hyperscale and elastic pools. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md), [technology-selection-guide-databases.md](../../architecture/tech-select-guide/technology-selection-guide-databases.md). Tier follows load testing. Serverless and elastic pools are not assessed. |
| SQL-MS-062 | SQL Database: Consider reserved capacity and tune backup storage use. | Not covered | Neither is discussed for SQL. |
| SQL-MS-063 | SQL Database: Optimise queries to reduce resource use. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Consumers own queries; no guidance. |
| SQL-MS-064 | SQL Database: Scale down in periods of low use. | Not covered | Scaling schedules are not discussed. |
| SQL-MS-065 | Managed Instance: Keep a cost model for always-on compute, storage, licensing and chargeback. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Cost tags and licence position are listed as unverified; no model. |
| SQL-MS-066 | Managed Instance: Monitor cost and utilisation and set budget and anomaly alerts. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Budgets are required but unset. |
| SQL-MS-067 | Managed Instance: Rightsize and use General Purpose, licence benefits, reservations and standby replicas. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md), [technology-selection-guide-databases.md](../../architecture/tech-select-guide/technology-selection-guide-databases.md). Tier and licence costs are to be compared; the standby benefit is described. |
| SQL-MS-068 | Managed Instance: Make non-production cheaper and consider geo-restore for non-critical recovery. | Not covered | Non-production profiles are not designed. |
| SQL-MS-069 | Managed Instance: Consider instance pools for small instances. | Not covered | Instance pools are not discussed. |
| SQL-MS-070 | SQL Database: Select the service tier from capacity planning. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Load testing is advised; no capacity plan. |
| SQL-MS-071 | SQL Database: Use Query Performance Insight and performance recommendations to size correctly. | Not covered | Not discussed. |
| SQL-MS-072 | SQL Database: Tune backup storage consumption. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Retention cost is to be compared; no method. |
| SQL-MS-073 | SQL Database: Consider serverless for intermittent single databases. | Not covered | Serverless is not assessed. Long-term retention (SQL-STD-010) and geo-replication stop auto-pause. |
| SQL-MS-074 | SQL Database: Consider Hyperscale for all workload types. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md), [technology-selection-guide-databases.md](../../architecture/tech-select-guide/technology-selection-guide-databases.md). This repository treats Hyperscale as an exception, a deviation that still needs an owner rationale. |
| SQL-MS-075 | SQL Database: Buy reserved capacity for steady compute. | Not covered | Not discussed for SQL. |
| SQL-MS-076 | SQL Database: Apply Azure Hybrid Benefit for eligible licences. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md), [technology-selection-guide-databases.md](../../architecture/tech-select-guide/technology-selection-guide-databases.md). Licence position is unverified. For existing provisioned Hyperscale single databases the benefit lasts only until December 2026. |
| SQL-MS-077 | SQL Database: Use elastic pools for databases with varying demand. | Not covered | Elastic pools are not assessed. |
| SQL-MS-078 | Managed Instance: Reduce reserved storage that is far above use. | Not covered | Not discussed. |
| SQL-MS-079 | Managed Instance: Apply Azure Hybrid Benefit, and release it when an instance is stopped. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Licence position is unverified; the stop step is not covered. |
| SQL-MS-080 | Managed Instance: Buy reserved capacity for steady instances. | Not covered | Not discussed for SQL. |
| SQL-MS-081 | Managed Instance: Use a licence-free standby replica for disaster recovery only. | You do it | [technology-selection-guide-databases.md](../../architecture/tech-select-guide/technology-selection-guide-databases.md). The selection guide states the condition; eligibility is yours to confirm. |
| SQL-MS-082 | Managed Instance: Stop General Purpose instances when idle; zone redundancy and failover groups prevent it. | Not covered | Not designed. SQL-STD-009 zone redundancy blocks stop for production. |
| SQL-MS-083 | Managed Instance: Deploy instance pools where isolation needs allow. | Not covered | Not discussed. |

### Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| SQL-MS-084 | SQL Database: Use the monitoring and performance tuning guidance. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Monitoring is a duty with no signals defined. |
| SQL-MS-085 | SQL Database: Deploy with infrastructure as code and current API versions. | Not covered | No SQL Terraform module or root exists. |
| SQL-MS-086 | SQL Database: Monitor CPU and IO first and model workload health. | Not covered | Health model and signals are missing. |
| SQL-MS-087 | SQL Database: Use Azure Backup and test the backup strategy. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Restore testing is advised; Azure Backup is not discussed. The Azure Backup overview does not list Azure SQL Database, and the security baseline (benchmark v1.0) marks Azure Backup unsupported. Confirm support before relying on it; use built-in point-in-time and long-term retention. |
| SQL-MS-088 | SQL Database: Move database administrators to cloud-native and DevOps practice. | Not covered | Not discussed. |
| SQL-MS-089 | SQL Database: For AI patterns, evaluate native vector search. | Not covered | Out of scope here. |
| SQL-MS-090 | Managed Instance: Plan safe deployment for long management operations, testing in non-production first. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Change planning is outlined; operation durations are not. |
| SQL-MS-091 | Managed Instance: Layer infrastructure as code: network, then identity, then instance, with drift detection and policy. | Not covered | No module. An Azure Verified Module is noted but not implemented. |
| SQL-MS-092 | Managed Instance: Separate infrastructure and schema pipelines, with compatibility checks and approvals. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Compatibility testing is advised; no pipeline. |
| SQL-MS-093 | Managed Instance: Combine Azure Monitor with DMVs, Query Store and extended events, and subscribe to maintenance notices. | Not covered | Monitoring design is missing. |
| SQL-MS-094 | Managed Instance: Automate maintenance with SQL Agent and Azure automation. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Agent steps are tested for compatibility; no automation. |
| SQL-MS-095 | Managed Instance: Test management operations and instance features on a real managed instance. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Required jobs and features are to be tested. |
| SQL-MS-096 | SQL Database: Monitor with tools such as database watcher. | Not covered | Monitoring tools are not chosen. |
| SQL-MS-097 | SQL Database: Deploy SQL projects through CI/CD. | Not covered | Schema delivery belongs to consumers and is not covered. |
| SQL-MS-098 | SQL Database: Put a controlled restart in troubleshooting runbooks, checking Service Health first. | Not covered | No SQL runbook exists. |
| SQL-MS-099 | SQL Database: Use Azure Backup for central, long-term and cross-region recovery. | Not covered | Azure Backup is not discussed. The Azure Backup overview does not list Azure SQL Database, and the security baseline (benchmark v1.0) marks Azure Backup unsupported. Confirm support before relying on it; use built-in point-in-time and long-term retention. |
| SQL-MS-100 | Managed Instance: Track management operation progress and cancel stalled ones. | Not covered | Not discussed. |
| SQL-MS-101 | Managed Instance: Deploy networking prerequisites as a separate module before the instance. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Prerequisites are listed; no module. |
| SQL-MS-102 | Managed Instance: Set pipeline timeouts to documented durations and poll operation status. | Not covered | Not discussed. |
| SQL-MS-103 | Managed Instance: Send all relevant resource logs and the activity log to Log Analytics. | Not covered | No diagnostic settings are defined. SQL-STD-006 covers audit only. |
| SQL-MS-104 | Managed Instance: Set up advance notices for planned maintenance. | Not covered | Not discussed. |
| SQL-MS-105 | Managed Instance: Alert on slow or failed management operations. | Not covered | Not discussed. |
| SQL-MS-106 | Managed Instance: Schedule SQL Agent jobs for indexes, statistics and consistency checks. | Not covered | Maintenance jobs are not defined. |
| SQL-MS-107 | Managed Instance: Check T-SQL compatibility and instance features in deployment validation. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md), [technology-selection-guide-databases.md](../../architecture/tech-select-guide/technology-selection-guide-databases.md). Compatibility and job step tests are advised. |

### Performance Efficiency

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| SQL-MS-108 | SQL Database: Use the performance and tuning guidance. | Not covered | Not linked. |
| SQL-MS-109 | SQL Database: Prefer the vCore model, review resource limits and set MAXDOP. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Tier follows load testing; purchasing model, limits and MAXDOP are not covered. |
| SQL-MS-110 | SQL Database: Offload reads, use current drivers and connection pooling, and understand elastic pool governance. | Not covered | Client code and read scale are not covered. |
| SQL-MS-111 | SQL Database: For large workloads, consider database-level rather than server-level auditing. | Not covered | Not discussed. SQL-STD-006 allows either. |
| SQL-MS-112 | SQL Database: Prefer native SQL functions. | Not covered | Consumers own queries. |
| SQL-MS-113 | Managed Instance: Plan capacity for all databases that share the instance, with headroom. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Load profile and limits are listed as unverified. |
| SQL-MS-114 | Managed Instance: Match hardware generation, tier and connection type to the workload. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Tier choice follows testing; hardware and connection type are not covered. |
| SQL-MS-115 | Managed Instance: Plan vertical scaling windows and use the readable secondary or flexible memory. | You do it | [technology-selection-guide-databases.md](../../architecture/tech-select-guide/technology-selection-guide-databases.md). The selection guide notes the readable secondary only. |
| SQL-MS-116 | Managed Instance: Load test concurrent multi-database behaviour and failover recovery. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Benchmarking is advised; no test or baseline. |
| SQL-MS-117 | Managed Instance: Monitor instance and database resource use, log write rate and TempDB. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Replica lag, IO and storage growth are named for testing only. |
| SQL-MS-118 | Managed Instance: Tune queries and work within TempDB, log rate and IOPS limits. | Not covered | Not discussed. |
| SQL-MS-119 | SQL Database: Apply performance recommendations. | Not covered | Query and database tuning are not covered. |
| SQL-MS-120 | SQL Database: Configure automatic tuning. | Not covered | Query and database tuning are not covered. |
| SQL-MS-121 | SQL Database: Use Query Store to find plan regressions. | Not covered | Query and database tuning are not covered. |
| SQL-MS-122 | SQL Database: Use Query Performance Insight to find costly queries. | Not covered | Query and database tuning are not covered. |
| SQL-MS-123 | SQL Database: Diagnose high CPU with the built-in tools. | Not covered | Query and database tuning are not covered. |
| SQL-MS-124 | SQL Database: Understand and resolve blocking and deadlocks. | Not covered | Query and database tuning are not covered. |
| SQL-MS-125 | SQL Database: Review usage and scale databases or pools. | You do it | [azure-sql-platform.md](../../architecture/reference-architectures/data/azure-sql-platform.md). Capacity monitoring is a duty; no review cycle. |
| SQL-MS-126 | SQL Database: Consider in-memory objects. | Not covered | Not discussed. |
| SQL-MS-127 | Managed Instance: Choose hardware by memory per vCore when memory is the limit. | Not covered | Not discussed. |
| SQL-MS-128 | Managed Instance: Use the Redirect connection type on the VNet-local endpoint. | Not covered | Connection type is not discussed. |
| SQL-MS-129 | Managed Instance: Send read-only work to the Business Critical secondary or geo-secondary. | You do it | [technology-selection-guide-databases.md](../../architecture/tech-select-guide/technology-selection-guide-databases.md). The selection guide notes the secondary; routing is not designed. |
| SQL-MS-130 | Managed Instance: Run Query Store in read-write mode and create indexes manually. | Not covered | Not discussed. |
| SQL-MS-131 | Managed Instance: Use in-memory OLTP on Business Critical for high throughput. | Not covered | Not discussed. |
| SQL-MS-132 | Managed Instance: Use resource governor to stop noisy neighbours. | Not covered | Capacity exhaustion is a recorded risk; resource governor is not discussed. |
| SQL-MS-133 | Managed Instance: Plan for fixed TempDB allocation. | Not covered | Not discussed. |
| SQL-MS-134 | Managed Instance: Size General Purpose data files for IOPS. | Not covered | Not discussed. |
