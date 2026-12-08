---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# SQL Server enabled by Azure Arc platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; data domain with
management, network, identity and security dependencies; owner and review
unverified. [Shared baseline](selection-platform-common.md) provides
S-REQ-001–006, operating obligations, control gaps and gates.
Use it to manage SQL Server instances hosted outside Azure through Azure. It
does not move or host the database
([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)).
SQL Server in Azure virtual machines is not supported by this service.

The platform recommends onboarding, extension, licensing and policy
management. Instance owners keep responsibility for the host, SQL Server,
data, availability and recovery. Estate inventory, licence position, region and
feature choices are inputs the adopting organisation supplies.

## Topology, flows and decisions

**Diagram placeholder:** SQL host, Connected Machine agent, Azure extension for
SQL Server, proxy or private path, Azure services and operator boundary. No
figure exists. The agent and extension use outbound HTTPS on TCP 443, through a
configurable proxy, ExpressRoute, Private Link or the internet. Private Link is
not supported for the `<region>.arcdataservices.com` inventory and usage upload
endpoint ([overview](https://learn.microsoft.com/sql/sql-server/azure-arc/overview)),
so a design cannot be private end to end.

Support facts from the same overview:

- SQL Server 2014 and later, 64-bit, on listed Windows and Linux releases.
- Containers and the Business Intelligence edition are not supported.
- The Arc-enabled server and SQL Server resources should use the same region,
  from a limited region list.
- Only extension versions released within the last year are supported.
- Features differ by operating system, version, edition and licence type.
  Several, including best practices and migration assessment, are Windows only.

| ID and requirements | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| AR-D1; S-REQ-001 | Check each instance against the support matrices before onboarding, and record the features it can actually use. |
| AR-D2; S-REQ-002 | Agree outbound endpoints, proxy and the public upload path with network and security owners. Confirm [least privilege mode](https://learn.microsoft.com/sql/sql-server/azure-arc/configure-least-privilege) is on. It is the default only in newer extension versions and is not supported on Linux; the overview still lists it as off by default. |
| AR-D3; S-REQ-002 | Use Microsoft Entra authentication where supported; it needs SQL Server 2022 or later. Older instances keep their existing authentication controls. |
| AR-D4; S-REQ-003 | Keep an established backup and HA design as the source of recovery. Treat Arc automated local backups (preview) as optional; the overview is inconsistent on whether point-in-time restore is preview, so treat it as preview until verified. |
| AR-D5; S-REQ-004 | Set the licence type deliberately. Pay-as-you-go bills through Azure for SQL Server 2012 and later; on Linux all instances are billed as active. Arc connection itself supports 2014 and later. Extended Security Updates are a subscription, for up to three years after end of support. |
| AR-D6; S-REQ-005 | Decide separately on best practices assessment, Defender for Cloud, monitoring (preview) and automatic updates. Do not assume these are all off: performance metric collection (preview) and migration assessment are enabled by default ([overview](https://learn.microsoft.com/en-us/sql/sql-server/azure-arc/overview)), so turn off what you have not approved. Some need the Azure Monitor agent and a Log Analytics workspace, with added cost and data flows. |

AR-T1: a privileged Azure role reaching on-premises SQL hosts, including
through Run Command (S-REQ-002, GR-002); security owner limits and audits
roles. AR-T2: unexpected billing from licence settings (S-REQ-004); platform
and finance review them. Formal threat model and residual-risk acceptance
absent.

## WAF and operations

Reliability: losing Azure connectivity must not be assumed harmless for
Azure-dependent features such as Entra authentication or billing; test it
(AR-D3/5), behaviour unverified. Security: least privilege and role review
(AR-D2). Cost Optimization: reconcile licences, ESU and telemetry cost
(AR-D5/6). Operational Excellence: monitor agent and extension health and keep
versions current (AR-D1). Performance Efficiency: measure agent and extension
overhead on the host; the recommended minimum is 2 cores and 512 MB of
available memory.

Onboard in waves with outbound and permission tests. Offboarding removes the
extension and agent only after licensing, ESU and monitoring effects are
reviewed. For migration paths, see Microsoft's
[migration overview](https://learn.microsoft.com/en-us/sql/sql-server/azure-arc/migration-overview).
The [Azure SQL platform](azure-sql-platform.md) describes the Managed Instance
target, not the migration.

## Deployment and open items

Terraform: no Azure Verified Module for SQL Server enabled by Azure Arc is
identified. This repository implements no module for it, and no guardrail
coverage is established. Azure resource tags (GR-003) apply to the Arc
resources; check host controls separately.

Microsoft Learn links above were opened and checked 2026-12-08. Other
behaviour is unverified.
AR-OPEN-001: instance, network and licence owners confirm eligibility, paths
and billing. AR-OPEN-002: engineering establishes onboarding and policy
coverage. Both open.
