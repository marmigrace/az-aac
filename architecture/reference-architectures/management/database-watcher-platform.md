---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Database watcher platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; management domain
with data, identity and networking dependencies. Owner and review unverified.

**Do not adopt Database watcher. It is a preview service that is being
retired.** Microsoft's
[overview](https://learn.microsoft.com/azure/azure-sql/database-watcher-overview)
states:

- It retires on 30 April 2027 and will not reach general availability.
- From 9 November 2026, you cannot create new watchers or edit existing ones.
- Existing watchers keep collecting until retirement, then stop and cannot be
  restarted.
- Microsoft directs users to Database Hub in Microsoft Fabric. Database Hub's
  maturity, coverage and fit are unverified here.

This outline covers only operating existing watchers and leaving them. The
platform owner runs the transition. Database owners confirm the replacement
shows what they need.

## What an existing watcher contains

The same [overview](https://learn.microsoft.com/azure/azure-sql/database-watcher-overview)
describes it as monitoring for Azure SQL Database and Azure SQL Managed
Instance:

- Data goes to Azure Data Explorer or Real-Time Analytics in Microsoft Fabric.
- Dashboards use Azure Workbooks, and alert templates create Azure Monitor
  alert rules.
- Microsoft Entra authentication with the watcher's managed identity is the
  recommended way to reach targets. SQL authentication is also supported.
- Connectivity can be private, through managed private endpoints, or public.

Preview features carry separate terms and no service level agreement.

## Topology, flows and decisions

**Diagram placeholder:** SQL targets, watcher, data store, alert rules,
dashboard users and replacement monitoring. No figure exists. The data store
can hold query and configuration detail, so keep its access restricted.

| ID | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| DW-D1 | Do not create new dependencies on Database watcher; teams without a watcher need another monitoring option now. |
| DW-D2 | Move to a verified replacement well before 30 April 2027; running both for a period adds cost. |
| DW-D3 | Recreate and test the alerts you still need, then remove old rules; retirement does not delete them. |
| DW-D4 | Decide whether to keep or delete the data store; retained resources can continue to incur charges. |

DW-T1: monitoring and alerts stop at retirement with no replacement (DW-D2,
DW-D3). Operations proves replacement alert delivery before cutover.
DW-T2: leftover logins, roles, private endpoints, data and charges
(DW-D4, [GR-002](../../guardrails/GR-002-encryption-and-tls.md)). Database,
security and finance owners verify removal or authorised retention.

## Transition checklist

1. List watchers, targets, data stores, dashboards, queries and alert rules.
2. Agree the replacement and test it against required signals and access.
3. Export or retain history that the organisation requires.
4. Recreate and test alerts, then disable or delete the old rules.
5. Remove watcher logins, role grants and private endpoints.
6. Delete unneeded data store resources and confirm charges stop.

## WAF and operations

Reliability: avoid a monitoring gap (DW-D2). Security: remove access with the
watcher (step 5). Cost Optimization: remove retained resources (DW-D4).
Operational Excellence: assign an owner and a cutover date. Performance
Efficiency: confirm the replacement gives database owners the performance
detail they rely on.

Timing is urgent: this document's review date falls after the retirement date.
Remove or replace this outline once no watchers remain.

## Terraform and controls

Azure Verified Modules lists no
[Terraform resource module](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/)
for Database watcher. This repository implements none, and none is recommended
for a retiring service. Guardrail coverage is unverified.

## Sources and open items

DW-SRC-001: [Database watcher overview](https://learn.microsoft.com/azure/azure-sql/database-watcher-overview),
opened and checked 2026-12-08. The module index is outside Microsoft Learn,
checked the same day.

- DW-OPEN-001: database owners confirm whether any watcher exists.
- DW-OPEN-002: platform and database owners assess Database Hub or another
  replacement, including region, access and cost.
