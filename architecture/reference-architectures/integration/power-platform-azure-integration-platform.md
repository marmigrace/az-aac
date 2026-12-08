---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Power Platform integration with Azure reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; integration domain
with identity, network, data and management dependencies. Owner and review are
unverified.

Power Platform is a SaaS platform outside Azure resource management. Its
[environments](https://learn.microsoft.com/power-platform/admin/environments-overview)
are created under a Microsoft Entra tenant, bound to a geographic location and
managed in the Power Platform admin center. Azure RBAC, Azure Policy and Azure
tags therefore do not govern apps, flows or environments. The Azure-side
resources in this design (virtual networks, delegated subnets, the enterprise
policy and the services being called) are the part Azure controls can reach.

This design covers how Power Platform calls Azure and private resources. It
does not design apps, flows, Dataverse data models or licensing. The platform
administrator is recommended to own environments and data policies; the Azure
platform team networks and DNS; service owners the target APIs and data; makers
their apps and connections. Region, naming, tag values, targets, approvals and
risk acceptance are inputs from the adopting organisation.

## Topology, flows and decisions

**Diagram placeholder:** users, environment, connectors and Dataverse plug-ins,
delegated subnets, private endpoints, on-premises resources and egress. No
figure exists.

[Virtual network support](https://learn.microsoft.com/power-platform/admin/vnet-support-overview)
uses Azure subnet delegation for **outbound** runtime calls from Dataverse
plug-ins and supported connectors. Delegated traffic is subject to the
network's policies.

| ID | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| PP-D1 | Separate development, test and production environments. Do not run production workloads in the default environment: it gives all licensed users the maker role and has no backup guarantees. Do not base the development tier on unmanaged developer environments: new ones cannot be created from 15 November 2026, and existing ones are suspended from 15 December 2026. Dataverse for Teams environments also cannot be newly created from 15 November 2026, with suspension on 15 September 2027. Check existing estates now. |
| PP-D2 | Apply [data policies](https://learn.microsoft.com/power-platform/admin/wp-data-loss-prevention) to control connectors. Changes can suspend existing apps and flows, and full enforcement can take up to 24 hours. |
| PP-D3 | For private targets, use virtual network support. It requires [managed environments](https://learn.microsoft.com/power-platform/admin/vnet-support-setup-configure) and an associated Azure subscription. |
| PP-D4 | Size dedicated delegated subnets before use, in the Azure regions mapped to the environment's location; two virtual networks in different regions where the location has two. Changing the range later disrupts the feature. Restoring across environments is allowed only where both connect to the same virtual network, so plan recovery targets accordingly. |
| PP-D5 | Control egress from the delegated subnet and resolve private names through the virtual network's DNS. Microsoft suggests a NAT gateway for internet-bound calls; a NAT gateway alone is not destination filtering, so decide on firewall rules. Settle DNS server addresses before delegation: Microsoft warns that changing them can stop the environment working. |
| PP-D6 | Where many consumers need the same backend, consider publishing it through [API Management](azure-api-management-platform.md) and a custom connector. This is a repository recommendation, not a Microsoft requirement. |

Check each connector against the supported list: support is not universal. SQL
Server connections through an on-premises data gateway are not supported in
environments linked to a virtual network. Power BI and Power Platform dataflows
use the virtual network data gateway instead.

PP-T1: a connector moves organisational data to an unapproved service; test
data policies with permitted and blocked connectors (PP-D2). PP-T2: a stored
connection exposes backend access to people who should not have it; review
connection identity and sharing. PP-T3: enabling delegation breaks calls to
public endpoints or loses DNS resolution; test before enabling. Enabling or
disabling can cause up to 30 minutes of unavailability or instability. No formal
threat model or residual-risk acceptance exists.

## WAF and operations

Reliability: delegate both regions where required and test failover with the
backends (PP-D4). Security: PP-D2, D3 and D5. Cost Optimization: licensing,
managed environment entitlement and capacity are **unverified**. Operational
Excellence: promote solutions between environments through a pipeline and keep
an inventory of connectors and owners. Performance Efficiency: subnet address
space limits concurrent containers (PP-D4).

Onboard with an environment owner, classification, connector list and allowed
and denied path tests. On offboarding, remove connections and access, then
apply authorised export and retention before deleting the environment.

## Deployment and controls

This repository implements no Terraform for this integration. A resource-level
Azure Verified Module for the enterprise policy and the maturity of Terraform
support for Power Platform administration were not checked.
[GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md)
apply to the Azure-side resources. SaaS tenant controls need separate mapping.
No Checkov, OPA or Azure Policy coverage is evidenced.

## Sources and open items

Microsoft Learn pages linked above were opened and checked 2026-12-08. The
overview warns that calls to public resources start to break when network
policy blocks them, while its FAQ says internet access is available by default;
confirm actual egress in the target network. Inbound private access to Power
Platform, connector limits, and backup and recovery beyond the restore
restriction in PP-D4 are **unverified**.
PP-OPEN-001: administrators agree environment and data policy strategy.
PP-OPEN-002: network and service owners verify connectors, regions and egress.
