---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure AI services (Foundry Tools) platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; AI domain with
identity, network, data, security and management dependencies. Owner and review
are unverified. It is one common outline for offering prebuilt and customisable
AI APIs, not a design for each API.

[Foundry Tools](https://learn.microsoft.com/azure/ai-services/what-are-ai-services),
the current name for the APIs
this outline calls Azure AI services, include Speech, Translator, Language, Vision,
Document Intelligence, Content Understanding, Content Safety and others, mostly
available through REST APIs and SDKs. Models, agents and projects are covered
by the [Microsoft Foundry design](microsoft-foundry-platform.md), and search by
the [Azure AI Search design](azure-ai-search-platform.md). A shared model front
door is covered by the [AI gateway design](azure-ai-gateway-platform.md).

The platform team is recommended to own accounts, access, network and quotas;
consumers own use-case assessment, input data, output handling and quality
testing. Region, naming, tag values, targets, approvals and risk acceptance are
inputs from the adopting organisation.

## Topology, flows and decisions

**Diagram placeholder:** applications, managed identities, accounts, private
endpoints, DNS, data stores and monitoring. No figure exists.

Applications send content to an account endpoint and receive results. Some
services support training custom models on your data, and many offer containers
for on-premises use.

| ID | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| AIS-D1 | Select each API for a stated use case. Do not use retired services for new work: Microsoft lists Anomaly Detector, Content Moderator, LUIS, Metrics Advisor, Personalizer and QnA Maker. Also avoid new work on [Custom Vision](https://learn.microsoft.com/en-us/azure/ai-services/custom-vision-service/overview), which is retiring: Microsoft states support until 25 September 2028. |
| AIS-D2 | Decide single-service or multi-service accounts from access, cost, quota and blast-radius needs. Sharing reduces resources but widens a role or key's reach. |
| AIS-D3 | Use Microsoft Entra ID and managed identities, then [disable local authentication](https://learn.microsoft.com/azure/ai-services/disable-local-auth). Old keys can keep working for up to several hours, so verify with a rejected request. |
| AIS-D4 | [Restrict networks](https://learn.microsoft.com/azure/ai-services/cognitive-services-virtual-networks): accounts accept all networks by default. Use private endpoints and the custom subdomain, and deny public access where required. Deny-by-default also blocks requests from other Azure services and the Azure portal, so plan their access. A [custom subdomain](https://learn.microsoft.com/en-us/azure/ai-services/cognitive-services-custom-subdomains) cannot be changed once set. |
| AIS-D5 | Plan DNS per API. Azure OpenAI uses a different private DNS zone, and Speech private endpoints use a separate endpoint. |
| AIS-D6 | Agree which data may be sent, where it is processed and kept, and where a person must check results, before onboarding each API. |

AIS-T1: sensitive content is sent to an unapproved API or region (AIS-D6).
AIS-T2: a leaked key allows use and cost outside the application (AIS-D3).
AIS-T3: a wrong or biased result drives an automated action; test with
representative data and define fallback. No formal threat model, responsible AI
assessment or residual-risk acceptance exists.

## WAF and operations

Reliability: handle throttling and plan for a regional outage; account recovery
and failover options are **unverified**. Security: AIS-D3 to D5. Cost
Optimization: tiers and billing depend on transaction volume; many services
have an F0 free tier for trials. Operational Excellence: track API versions,
retirements and custom model lifecycle. Performance Efficiency: each tier sets
a transaction rate, so test peak load against it.

Onboard with a use case, data classification, quota, cost owner and allowed and
denied access tests. On offboarding, remove roles and endpoints and handle
custom models and training data. Then delete any model deployments, delete the
account and, if authorised, purge it; purge is irreversible. Provisioned
deployments [bill from creation to deletion](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/provisioned-throughput),
even when idle. Charges for those on a
[deleted resource continue until it is purged](https://learn.microsoft.com/en-us/azure/ai-services/recover-purge-resources).
Review reservations separately.

## Terraform and controls

An Azure Verified Module exists for Cognitive Services accounts
([AVM index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/),
checked 2026-12-08). This repository implements no module, pattern or runnable
root for it, and the module's inputs have not been assessed.
[GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md)
apply to network paths, encryption and tags. Microsoft documents a built-in
policy to audit or deny key access; no assignment, Checkov or OPA coverage is
evidenced here.

## Sources and open items

Microsoft Learn pages linked above were opened and checked 2026-12-08; the AVM
index is not a Microsoft Learn page. Per-API data retention, regions, limits,
network support, container terms and responsible AI obligations are
**unverified**. AIS-OPEN-001: consumers and data owners approve each use.
AIS-OPEN-002: engineering assesses the module and establishes control coverage.
