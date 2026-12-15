---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-03-13'
---

# Provision a private S1 search service and prove an index can be rebuilt

Guidance, version 0.1, 13 December 2026. Search service owner.
Catalogue `ai-search-standard`. Azure plan, deployment and index tests **NOT RUN**.

## Use this pattern?

The [module](../../../infra/terraform/modules/ai/ai-search/) creates a Dedicated
Azure AI Search service on Standard S1 with a system-assigned identity.
Public access, network bypass and API-key authentication are disabled.
Use it when producers push documents and applications query an independently managed index.

**[Deleting an index is irreversible](https://learn.microsoft.com/en-us/azure/reliability/reliability-foundry-iq).**
Keep source documents, permissions and the versioned index definition elsewhere.
This root provides no index, document loading, access grants, knowledge service or backup.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| Search is the only copy of the data | A rebuild requires an authoritative source | Choose a durable source using the [storage guide](../../tech-select-guide/technology-selection-guide-storage.md) first. |
| The workload needs indexers, enrichment or agent retrieval | Those paths need separate identity, network and cost decisions | Assess the [Search design](../../reference-architectures/ai/azure-ai-search-platform.md) before expanding scope. |

[Dedicated capacity](https://learn.microsoft.com/en-us/azure/search/search-sku-manage-costs)
costs grow with replicas multiplied by partitions. Include parallel rebuild storage, private access and monitoring.
Stop if the source cannot be replayed or the owner cannot fund the full test and cleanup window.

### What you supply

Use the [Search example](../../../infra/terraform/examples/ai-search/).

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `location`, `name`, `tags` | Dedicated group, available S1 region, unique service name and allocation tags | Platform owner |
| `replicas` | 1, 2 or 3. Reserve 1 for disposable tests. | Availability owner |
| `partitions` | 1, 2 or 3, sized for live and replacement indexes | Data owner |
| Deployer identity | Manage the service. Review AzureRM access to list admin and query keys separately from client roles. | Access owner |
| State backend | Dedicated encrypted `azurerm` state with restricted readers. Treat state and plans as secrets even with key access disabled. | State owner |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Delete an index or change [service](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/search_service) name, group or region | Searchable content disappears and recovery takes time | Keep versioned schema, source snapshot, permission mapping and a replay point. Rehearse rebuilding into a second index. |
| Select region and capacity | An unsuitable tier or region can require a new service | Verify quota, storage limits, supported features and transition path before choosing the service. |

## Logical diagram

This view shows the boundary between service provisioning and the separate data test.
[Editable drawing](../../diagrams/ai-search-standard-logical.drawio), guidance 0.1, search service owner.

![A producer pushes synthetic documents to a private search service. A separate reader queries the index. The source remains external.](../../diagrams/ai-search-standard-logical.drawio.svg)

The network owner connects the service. The data owner then creates and populates an index.
A successful service deployment says nothing about search results or user permissions.

## Assumptions, dependencies and constraints

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| [Private connectivity](../../standards/private-connectivity.md) | Network team | S1 meets the [private endpoint tier minimum](https://learn.microsoft.com/en-us/azure/search/service-create-private-endpoint). Validate endpoint approval and private resolution from each test client. |
| [Managed identities](../../standards/managed-identity.md) and grants | Access owner | Separate schema administration, document loading and querying. Use the narrowest scope each operation supports. |
| [Replica limits](https://learn.microsoft.com/en-us/azure/search/search-limits-quotas-capacity) | Service owner | Service-level agreement eligibility needs at least two replicas for queries and three for queries plus indexing. Check regional quota and zone support separately. |

### Well-Architected trade-offs

| Pillar | Decision and evidence |
| --- | --- |
| Reliability | Replicas address availability. Time a separate rebuild from the source to test recovery. |
| Security | Separate service roles from document entitlements. Test both with distinct identities. |
| Cost Optimization | Price all search units for the full service lifetime, including idle time. |
| Operational Excellence | Keep both schema versions during cutover. Compare query results and replay changes before switching back. |
| Performance Efficiency | Measure indexing delay, storage pressure and tail query latency under concurrent load before scaling. |

## Build it

From the example directory, set `LAB_DIR` to a protected directory outside this repository.
Keep a separate directory for each service's settings and saved plan.
These steps have not been run as written. Use only a separately approved lab with synthetic documents.

1. Confirm S1 availability and price `replicas × partitions` units. Validate storage headroom for an independent rebuild.
2. Run `terraform init -backend-config="$LAB_DIR/lab.hcl"` using the state owner's settings. Confirm the expected backend key.
3. Run `terraform plan -var-file="$LAB_DIR/lab.tfvars" -out="$LAB_DIR/lab.plan"` and `terraform show "$LAB_DIR/lab.plan"`. Expect one S1 service with agreed counts and system identity. Reject public access, bypass or local authentication.
4. Apply the approved file with `terraform apply "$LAB_DIR/lab.plan"`. Match the service name, ID and unit count. Have the network owner attach private access.
5. Verify an authorised private request and denial for a public client, an unassigned identity and a [key-only request](https://learn.microsoft.com/en-us/azure/search/search-security-enable-roles).
6. Create the [three-record fixture](../../runbooks/ai-search.md#rebuild-an-index) with two records for A and one for B. Verify all three upload results and reject writes by a reader.
7. Query `orchid` through an application that derives the group from the authenticated user. Expect one authorised match per group and none for an unassigned user. Test direct lookup by the other document's key and attempted filter substitution.
8. Rebuild a second index from the source and schema. Compare keys, results and permissions before switching a test client. Switch back and record recovery time.

## Requirement inheritance

The [Search standard](../../standards/ai-search.md) applies. Data tests remain separate from service configuration.

| ID | Disposition | Delivery or check |
| --- | --- | --- |
| SEA-STD-001 | Inherited | Verify public access off, no bypass and correct private resolution. Test both network paths. |
| SEA-STD-002 | Not applicable | Producers push documents. Any indexer needs a separate review of source access, enrichment and denied paths. |
| SEA-STD-003 | Inherited | Assign Microsoft Entra roles separately for schema, document writes and queries. Verify approved and denied operations. |
| SEA-STD-004 | Inherited | Check local authentication off and rejection of API keys on the private path. |
| SEA-STD-005 | Inherited | Test [document permissions](https://learn.microsoft.com/en-us/azure/search/search-security-rbac) independently. Deny end users direct index access where the application enforces filters. |
| SEA-STD-006 | Inherited | Verify classification, transport security, storage encryption and key ownership for the index and source. |
| SEA-STD-007 | Inherited | Check replica and partition counts in the plan. Compare quotas, failure behaviour and real load with targets. |
| SEA-STD-008 | Inherited | Time the second-index rebuild. Record source freshness, replay progress, count, permissions and result differences. |
| SEA-STD-009 | Inherited | Trigger alerts for a failed upload, query errors and sustained pressure. Verify delivery to an operator. |
| SEA-STD-010 | Inherited | Correlate unusual retrieval volume with caller records and privileged service changes. Test escalation. |
| SEA-STD-011 | Inherited | Approve a supported data API version and its migration date. Exclude knowledge capabilities until separately assessed. |
| SEA-STD-012 | Inherited | Replay representative searches and access tests before switching. Keep the previous index usable through rollback. |
| SEA-STD-013 | Inherited | Compare index size, query load and throttling with billed search units before adjusting capacity. |

## Run it

Search operations owns the service. The data owner maintains the source and rebuild process.
Follow the [Search runbook](../../runbooks/ai-search.md). Recovery remains untested.

| Alert | Signal | Response |
| --- | --- | --- |
| Missing results | Producer failures, document status and last successful replay | Stop cutover. Repair rejected records and reconcile against source keys. |
| Cross-group result | Synthetic permission test | Suspend the affected query path. Restore the prior permissions and repeat both users' tests. |

| Change | How to do it safely |
| --- | --- |
| Schema migration | Replay changes into the new index. Retain a current old copy until query and entitlement checks pass. |
| Cleanup | Retire only test indexes and the dedicated service after the source owner confirms recovery. Have the relevant owners withdraw grants and dedicated connections before service deletion. |

## Gaps and limits

The example restricts capacity choices. It implements no document filter, query application or recovery automation.
The [guardrail register](../../standards/all-resources/coverage.yaml) records partial GR-001 and GR-004 coverage.
The GR-001 [Checkov check](../../../infra/policy-as-code/checkov/ai-search/checks/GR_001_aisearch_network.py),
[OPA rule](../../../infra/policy-as-code/opa/ai-search/GR_001.rego),
[tests](../../../infra/policy-as-code/opa/ai-search/GR_001_test.rego) and
[Azure Policy candidate](../../../infra/policy-as-code/azure-policy/ai-search/GR-001-ai-search-public-access.json)
address only the public network flag on the service.
The GR-004 [Checkov check](../../../infra/policy-as-code/checkov/ai-search/checks/GR_004_ai_search_local_auth.py),
[OPA rule](../../../infra/policy-as-code/opa/ai-search/GR_004.rego) and
[Azure Policy candidate](../../../infra/policy-as-code/azure-policy/ai-search/GR-004-ai-search-local-auth.json)
address only `disableLocalAuth` on the service. Confirm Azure aliases and assignment separately.
Apply the [nine AI workload guardrails](../../standards/all-resources/ai-profile.md) alongside the platform guardrails.
Private resolution, bypass and connectivity need live tests. GR-002 encryption and GR-003 cost allocation lack service-specific policy checks.

## Sources

[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) informs private access.
[Evidence and open checks](../../../sources/claims/search-standard.yaml) cover Dedicated capacity and direct search only.
