---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Oracle AI Database@Azure platform

Oracle AI Database@Azure is an Oracle database service that you subscribe to in
Azure. It runs on Oracle Cloud Infrastructure (OCI), Oracle's cloud platform,
inside Microsoft data centres. Oracle's operations team patches and updates the
infrastructure through a connection to OCI. You need an OCI tenancy (your
organisation's OCI account), and your databases connect to an Azure virtual
network
([overview](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/database-overview)).

Read this if a workload needs Oracle features such as Real Application Clusters
(RAC, several database servers sharing one database) or Exadata (Oracle's
database hardware). To use it, follow [Start here](#start-here). This
repository cannot deploy the service yet.

## Document information

Design 0.1, 2026-12-08. Data domain, with networking, security, provider and
management dependencies. Accountable owner, baseline and deployment are
unverified. This is a recommended technology boundary, not a workload design,
deployment or approved exception.

## Business need, scope and contract

The [database selection guide](../../tech-select-guide/technology-selection-guide-databases.md)
(ODA-SRC-001) names Oracle Database@Azure as an architecture-review candidate
for requirements such as Oracle RAC or Exadata. The 2026-12-08 selection
request (ODA-SRC-002) asks for coverage, not approval. Compare
[Oracle on Azure VMs](database-engines-on-azure-vms-platform.md) against your
actual support and licensing requirements.

The product is now named Oracle AI Database@Azure (formerly Oracle
Database@Azure). RAC is supported on Exadata in this offering
([Microsoft FAQ](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure)).
RAC is not certified or supported on Azure VMs, as stated for Enterprise
Edition in the
[Oracle VM reference architectures](https://learn.microsoft.com/en-us/azure/virtual-machines/workloads/oracle/oracle-reference-architecture).
Consumers keep the decisions on workload schema, application architecture and
business continuity.

### Start here

The order and roles below are recommendations. No role has accepted them.

1. Consumer and architect: confirm the Oracle need and compare it with Oracle
   on Azure VMs. Done when ODA-DEC-001 records the result.
2. Procurement: answer the [purchasing checks](#purchasing-checks). Done when
   each has a written answer.
3. Platform owner: confirm the offering and
   [region availability](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/oracle-database-regions).
   Done when both are listed for your region.
4. Network and security: design the network and key custody (ODA-DEC-002) and
   recovery (ODA-DEC-003). Do this before anyone creates the subnet.
5. Architecture, security, engineering and operations: review the
   [gates](#operating-model-and-gates). Done when each approval is recorded.
6. Procurement and platform owner: only then purchase and follow
   [Microsoft's onboarding steps](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/onboard-oracle-database).
   They include linking an OCI account, registering with My Oracle Support and
   setting up role-based access control. Done when those steps are complete.

You can buy a private offer (Oracle Sales creates it in Azure Marketplace) or a
pay-as-you-go offer. See the onboarding page and the
[overview](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/database-overview).

### Purchasing checks

For purchasing terms, see the
[Microsoft FAQ](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure).

- Do you buy through a Cloud Solution Provider (CSP) or an Outsourcer Channel
  Agreement (OCA)? The service does not support either. Stop and talk to
  procurement, or choose another option.
- Would a multiparty private offer (a private offer made with a channel
  partner) help? It is supported in the US, UK and Canada.
- Do you plan to pay with Azure credits (Azure Credit Offers, ACO)? You cannot.
  Budget another way.
- Do you have a Microsoft Azure Consumption Commitment (MACC)? Payment for this
  service counts toward it.
- Where must Exadata backups and recovery keys reside? Confirm the destination,
  region and protection policy before purchase. See [Recovery](#recovery) for
  the Oracle-managed options. Check other offerings separately.

### Service contract

| Contract element | Recommendation and gaps |
| --- | --- |
| Consumers and interfaces | Workload teams request Oracle database capacity and connectivity. Database client and cloud management interfaces and versions are unagreed. |
| Variants and prerequisites | Choose from the [offerings](#offerings). Confirm region, capacity, Oracle and Azure accounts, OCI tenancy, commercial subscription and network integration. Consumer supplies vendor certification, edition, feature, scale, data residency and recovery needs. Verify availability and release status. |
| Expectations | Service level objective (SLO), support hours, capacity, recovery point and recovery time objectives (RPO/RTO), retention and onboarding lead time are unverified. No service commitment exists. |
| Ownership | Platform team recommends Azure integration and service configuration. Confirm Oracle and Microsoft duties and support escalation in contracts. Consumer owns data, schema, application and recovery acceptance. Enterprise services provide identity, connectivity, DNS, policy and monitoring. No hand-off is accepted. |

### Offerings

The offerings come from
[region availability](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/oracle-database-regions)
and the
[Microsoft FAQ](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure).
Oracle patches the infrastructure
([overview](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/database-overview)).
Who patches the guest operating system and database in each offering is
unverified.

| Offering | What the Microsoft FAQ says | RAC |
| --- | --- | --- |
| Exadata Database Service on Dedicated Infrastructure | Dedicated Oracle CPUs and storage, isolated at node level | Supported on Exadata |
| Autonomous Database on shared Exadata | Hardware shared across customers, databases logically isolated | Unverified |
| Autonomous Database on Dedicated Exadata | Hardware allocated to one customer, with automated database capabilities | Unverified |
| Exadata Database Service on Exascale Infrastructure | Not described | Unverified |
| Base Database Service | Generally available, with versions 19c or 23ai | Unverified |

The region page also lists Autonomous Recovery Service and GoldenGate. Pick an
offering by certification, isolation, how much automation you want and regional
availability.

### Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for current controls and gaps.
The earlier GR-001 to GR-003 rows describe only part of the baseline.

| Guardrails | Service scope and verification owner |
| --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md), [GR-005](../../standards/all-resources/GR-005-least-privilege.md), [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | Security and identity owners verify Azure and OCI identities, database grants and encryption keys. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md), [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md), [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Operations and data owners verify audit events across both providers, backup recovery and backup location. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md), [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md), [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Engineering and operations verify offering support, coordinated provider changes and configuration drift. |

These obligations do not prove automated coverage or live enforcement.
Record unsupported service-plane controls and compensating measures before adoption.
No non-applicability decision or exception is approved here.

## Requirements and traceability

ODA-SRC-003 is [GR-001](../../standards/all-resources/GR-001-network-isolation.md),
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). Sources
establish scope and repository intent, not approved workload targets.
The IDs below are local to this design v0.1. Revision, canonical shared model
and acceptance are unverified.

| Requirement | Source, recommended decision and controls | Validation and owner |
| --- | --- | --- |
| ODA-REQ-001: assess Oracle compatibility and provider contract | ODA-SRC-001, ODA-SRC-002, ODA-DEC-001. | Consumer and vendor verify edition, RAC/Exadata, region and certification. |
| ODA-REQ-002: protect client, admin and provider boundaries | ODA-SRC-003, ODA-DEC-002, GR-001, GR-002. | Security and network teams test paths, identity, TLS and keys. |
| ODA-REQ-003: define availability and data recovery | ODA-SRC-001, ODA-SRC-002, ODA-DEC-003. | Data and platform owners agree RPO/RTO, test failover and restore. |
| ODA-REQ-004: assess capacity and cost attribution | ODA-SRC-003, ODA-DEC-004, GR-003. | Finance and licence owners verify commercial terms, tags and billing. |
| ODA-REQ-005: establish operational and control evidence | ODA-SRC-002, ODA-DEC-005. | Engineering and operations obtain runbooks, tests and acceptance. |
| ODA-REQ-006: control identity, audit and deletion on every management plane | Recommendation of this design, with no external or repository source. ODA-DEC-002, ODA-DEC-003. | Security and provider owners test access, audit export and deletion controls. |

## Platform architecture and decisions

### Warnings before you design

These choices are hard or impossible to reverse.

- You cannot change the delegated subnet's network mask after creation
  ([network planning](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/oracle-database-network-plan)).
- If you need advanced network features, for example network security groups
  (NSGs) on the delegated subnet, register for them before you create the
  subnet. They apply only to new deployments (same page).
- Never delete a Key Vault key that a database uses. The database loses the
  ability to decrypt its data
  ([Key Vault integration](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/manage-oracle-transparent-data-encryption-azure-key-vault)).
- Moving database keys to Key Vault is one-way in the OCI console and API (same
  page).
- Before you delete or terminate anything, confirm that an independent, tested
  copy of the data exists. What deletion or contract termination does to
  each retained backup and its keys needs confirmation.

### Flows and boundaries

The [Exadata backup view](#recovery) shows where recovery data can reside.
The client and management network layout still depends on the chosen offering and region.

Clients connect to private IP addresses in your virtual network
([Microsoft FAQ](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure)).
Operators work in the Azure portal and APIs. Some container and pluggable database tasks use
the OCI console
([overview](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/database-overview)).
Provider operations and support, telemetry and backup flows cross
organisational boundaries. Landing-zone, DNS, identity, monitoring and key
services are external dependencies, not assumed implemented. Their
compatibility and ownership need agreement.

| Decision | Requirements | Recommendation and trade-off |
| --- | --- | --- |
| ODA-DEC-001 | ODA-REQ-001 | Assess Oracle Database@Azure for Oracle-specific requirements, including Exadata and RAC only where the chosen offering supports them. Compare a VM alternative on certification, licensing, availability, portability and operational duties. Oracle and Microsoft describe the joint offering in the [Microsoft FAQ](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure). Check provider and commercial scope. |
| ODA-DEC-002 | ODA-REQ-002, ODA-REQ-006 | Use the delegated subnet model in [Network and keys](#network-and-keys). Default to no public database endpoint, deny-by-default network rules, encrypted client connections and DNS tested from intended clients. Verify the offering supports each. Private network placement does not replace database authorisation. |
| ODA-DEC-003 | ODA-REQ-003, ODA-REQ-005, ODA-REQ-006 | Choose availability and recovery by failure scenario, as in [Recovery](#recovery). RAC is not itself a backup. Test actual recovery. |
| ODA-DEC-004 | ODA-REQ-004 | Agree commercial, licence and support terms with both providers. Budget infrastructure, database capacity, backup, network, telemetry and standby, as in [Cost](#cost). Capacity and availability may trade off with cost and regional placement. |
| ODA-DEC-005 | ODA-REQ-005 | Define change windows, database and infrastructure patch ownership, monitoring, joint incident escalation and reversible migration and cutover. Metrics and logs are [available in Azure Monitor](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/database-overview). Provider dependencies and split support can increase coordination and recovery time. |

### Network and keys

The database cluster connects through a virtual network card in a subnet
delegated to `Oracle.Database/networkAttachment`. Connecting to the database
through a private endpoint is not supported
([network planning](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/oracle-database-network-plan)).
GR-001 therefore needs a recorded reason, compensating controls, accountable
approver and review or expiry date. Record the same for any other unsupported
path or justified public exposure. Design address planning, DNS, identity,
administrative access, encrypted client paths and key custody explicitly.

Plan for these limits, from the same page:

- One delegated subnet per virtual network, and IPv4 only.
- Network security groups (NSGs) on the delegated subnet work only with
  advanced network features. User-defined routes work with or without them.
- Advanced network features need feature registration and are limited to the
  listed regions. Registration can take up to 60 minutes.
- Cross-region virtual network peering needs advanced network features.
- Do not peer an advanced-feature network with a default-feature network when
  both are in the same Oracle availability zone. This is not supported.
- Azure load balancers are not supported for database cluster traffic.
- A route through a firewall must be at least as specific as the delegated
  subnet. Broader routes can drop traffic or not take effect.
- Without advanced features, traffic from the delegated subnet that must cross a
  gateway (for example, to on-premises) needs specific routes on that subnet.
  Set the next hop to the firewall or network virtual appliance in the hub.
  Without these routes, traffic can bypass required inspection or not arrive.
- Rules can exist in both Azure NSGs and OCI. Keep them aligned by hand.

The [troubleshooting page](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/oracle-database-troubleshoot-autonomous-database-services)
says the client subnet reserves 13 IP addresses. It also says that when you
provision Exadata in a private DNS zone, you can select only zones with four
labels or fewer. Address ranges are an adopter
input and must not overlap connected networks. Apply the
[virtual network standard](../../standards/virtual-network.md) where the
delegated subnet allows it.

Data is encrypted at rest
([Microsoft FAQ](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure)).
Exadata Database Service can keep its Transparent Data Encryption (TDE) master
keys in Azure Key Vault
([integration](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/manage-oracle-transparent-data-encryption-azure-key-vault)).
If you choose that:

- Apply the [Key Vault standard](../../standards/key-vault.md).
- Microsoft strongly recommends Premium or Managed HSM (hardware security
  module) for production. Managed HSM requires Private Link.
- Plan advanced networking and outbound access to Microsoft Entra ID first.
- Put the vault and VM cluster in the same tenant and resource group. Microsoft
  describes this as a known issue.
- Rotate keys from the Oracle side only. Do not use a Key Vault rotation policy.
- The console cannot move a database directly to another external key store.

### Recovery

Business continuity uses OCI managed Backup and Oracle Data Guard (a standby
database). Data Guard traffic can cross zones or regions over the Azure or OCI
backbone
([Microsoft FAQ](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure)).
To keep cross-region traffic on Azure, use advanced network features and
cross-region peering.

For **Exadata Database**, Oracle lists Object Storage and Autonomous Recovery
Service as separate destinations for automatic backups. With Recovery Service,
the protection policy controls the storage location. Backups default to Oracle
Cloud. An eligible policy can keep them in the same cloud as the database.
[Exadata automatic backups](https://docs.oracle.com/en-us/iaas/Content/database-at-azure/azubu-backup-exadata-database-automatic.html) · [Recovery Service backup location](https://docs.oracle.com/en-us/iaas/recovery-service/doc/azure-multicloud-recoveryservice.html).

The two paths below show what to check before accepting Exadata backup residency.

![Exadata automatic backups can use Object Storage or Recovery Service. Recovery Service stores backups in Oracle Cloud by default, or in Azure with the same-cloud policy option.](../../diagrams/exadata-automatic-backups.drawio.svg)

Record the selected destination, policy and key location. Restore a database with
those keys and record the recovered application data and elapsed time.
[Editable drawing](../../diagrams/exadata-automatic-backups.drawio).

Assess database node failure separately from site failure, backup, logical
corruption and restore.

| Candidate | Protects against | Status |
| --- | --- | --- |
| RAC | Database server failure | Does not replace a standby or backup |
| Standby in the same zone | Cluster or database failure | Support unverified |
| Standby in another zone | Zone failure | Support for your offering and region unverified |
| Standby in another region | Region failure | Support for your offering and region unverified |
| Backup and restore | Logical corruption and deletion | Retention and restore time unverified |

Region and zone are adopter inputs. Each standby adds cost. Confirm which tasks
the provider does and which you do, backup destination, retention, recovery
dependencies and cross-region support.

### Cost

- Payment appears on your Azure invoice. You can bring your own licence or use
  a licence-included option
  ([overview](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/database-overview),
  [FAQ](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure)).
- A GoldenGate licence is not included in a private offer (FAQ).
- Virtual network traffic is charged at the current price (FAQ).
- The FAQ gives a smallest Exadata X9M configuration of two database servers and
  three storage servers. Confirm the current minimum with Oracle.
- Before selection, confirm the minimum commitment, term, exit conditions and
  billing for idle and standby capacity. These are unverified.
- Confirm how tags and charges are allocated. Do not assume Azure tags cover
  provider charges.

The original review checked Microsoft Learn on 8 December 2026. The recovery
review checked Oracle's Exadata backup and protection policy guidance on
12 December 2026. Confirm current regional availability, commercial terms and
vendor support for the chosen offering before selection.

## Security and threats

Assets include database contents, backups, privileged accounts, keys,
configuration and provider links. Client, management, backup, provider and
monitoring flows cross trust boundaries. Formal threat review is outstanding.

There are three management planes. Do not assume that Azure role assignments or
Azure Policy control the other two.

| Plane | What to know |
| --- | --- |
| Azure resources (portal, APIs) | Uses Azure identity and access management |
| OCI tenancy (console, APIs) | OCI identity and access management [can be federated](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/faq-oracle-database-azure) with Microsoft Entra ID. It has its own [groups](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/oracle-database-groups-roles). |
| Database | Database accounts and authorisation |

For each plane, the security owner should require:

- A named identity source or federation, with multifactor authentication.
- Least-privilege roles.
- A named owner for emergency (break-glass) access.
- Audit logs exported to the enterprise monitoring service.
- Protection against deletion, and review of any plan that deletes
  infrastructure, databases or backups.

An Azure resource lock affects termination. Oracle recommends removing locks
before you terminate a resource, because the service cannot delete locked
resources
([troubleshooting](https://learn.microsoft.com/en-us/azure/oracle/oracle-db/oracle-database-troubleshoot-autonomous-database-services)).
Make lock removal an approved step.

| Risk | Requirement and recommended mitigation | Evidence and residual risk |
| --- | --- | --- |
| ODA-RISK-001: cross-provider or privileged access compromise | ODA-REQ-002, ODA-REQ-006, GR-001, GR-002. Security and provider owners restrict and audit access on all three planes. | Network, identity and denial tests absent. Risk acceptance unverified. |
| ODA-RISK-002: backup, key or regional failure | ODA-REQ-003, GR-002. Data and provider owners define recovery and key custody. | Restore and failure tests absent. Residual data loss remains possible. |
| ODA-RISK-003: support or licence gap | ODA-REQ-001, ODA-REQ-004, ODA-REQ-005. Platform and procurement validate both provider contracts and escalation. | Written terms, runbook and acceptance absent. |
| ODA-RISK-004: accidental or malicious deletion | ODA-REQ-003, ODA-REQ-006. Data and security owners protect resources, keys and backups and keep an independent copy. | Provider retention behaviour unverified. Deletion and restore tests absent. |

## Well-Architected assessment

| Pillar | Requirement and trade-off or gap |
| --- | --- |
| Reliability | ODA-REQ-003: test database node, zone, region and recovery scenarios separately. Verify provider dependencies. |
| Security | ODA-REQ-002, ODA-REQ-006: review network, identities, audit, encryption and keys across both providers. Trust does not follow from co-location. |
| Cost Optimization | ODA-REQ-004: compare capacity, standby, licences and support. Commercial and attribution evidence is missing. |
| Operational Excellence | ODA-REQ-005: coordinate patching, monitoring and incident escalation between providers and database operators. |
| Performance Efficiency | ODA-REQ-004: benchmark application-to-database latency, IO, concurrency and scale in the supported region. |

## Patterns, deployment and guardrails

The [Oracle operating pattern](../../patterns/data/oracle-managed.md), [standard](../../standards/oracle-database-at-azure.md) and [runbook](../../runbooks/oracle-database-at-azure-operations.md) exist as guidance.
They do not supply a complete dual-provider Terraform composition or live recovery evidence.
Engineering and the repository owner must agree the Azure and OCI implementation boundary.
Cross-domain composition belongs in the [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md), currently limited to base networking and optional network candidates.
State ownership, provider versions and operational tests remain open.

| Trace | Checkov | OPA and unit tests | Azure Policy and assignment | Action |
| --- | --- | --- | --- | --- |
| ODA-REQ-002, GR-001 | Service coverage unverified. | Coverage and tests unverified. | Definition and assignment unverified. | Network and policy owners verify provider and client paths. |
| ODA-REQ-002, ODA-REQ-003, GR-002 | Service coverage unverified. | Coverage and tests unverified. | Definition and assignment unverified. | Security and policy owners verify database, backup, key and TLS coverage. |
| ODA-REQ-004, GR-003 | Service coverage unverified. | Coverage and tests unverified. | Definition and assignment unverified. | Governance and policy owners verify tag support and cost attribution across providers. |

No enforcement, local test, live assignment or tested revision is evidenced.

## Operating model and gates

All procedures and responsibilities below are unagreed.

| Activity | Recommendation |
| --- | --- |
| Onboarding | Platform team confirms provider prerequisites and contract. Consumer provides certification and tests clients. |
| Operations | Platform team and providers agree patching, monitoring, backup and incident responsibilities. Consumer validates data and application recovery. |
| Change | Test compatibility and migration, define rollback triggers and assess irreversible changes. A restore may be required. |
| Exceptions | Record scope, risk, compensating controls, approver and expiry. |
| Offboarding | Require authorised export, a tested independent copy, retention, disposal, key and access removal and provider contract termination. Keep keys until no retained data or backup needs them. |

Recommended gates:

1. Platform owner reviews the design.
2. Architecture, security, engineering and operations separately approve the
   design and threat model.
3. Engineering, security and operations verify deployability, tests and
   runbooks.

Environment authorisation and live verification are separate. No gate or
exception acceptance is evidenced.

| Open item | Owner and action |
| --- | --- |
| ODA-OPEN-001 | Consumer, providers and platform confirm requirements, support, contracts, SLOs and regional availability. |
| ODA-OPEN-002 | Evidence-verifier checks Microsoft and Oracle primary sources and release status. The cited Microsoft Learn pages were opened on 2026-12-08. The rest is unverified. |
| ODA-OPEN-003 | Security, provider and data owners complete threat model, flow, high availability and recovery tests and accept residual risks. |
| ODA-OPEN-004 | Engineering, policy and operations owners establish patterns, control lifecycle, deployment, diagrams and separate gate evidence. |

Drafting validation: the selection guide, template, register, guardrails and
related data designs were read. Cited Microsoft Learn sources were opened on
2026-12-08. The repository link, document and public safety checks
(`check_links.py`, `validate_docs.py`, `check_public_safety.py`) passed.
`check_claims.py` was not run. No other automated check, control test,
deployment or Azure verification was performed.

### Validation checklist

- [ ] Confirm provider feature, contract, support and regional evidence.
- [ ] Agree requirements, service contract, threat model and residual risk.
- [ ] Exercise access, failure, restore and cross-provider escalation.
- [ ] Verify implementation, controls, diagram and separate gate acceptances.
