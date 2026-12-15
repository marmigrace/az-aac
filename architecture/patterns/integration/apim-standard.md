---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-06-13'
---

# An internal API Management gateway for development and testing

Guidance, version 0.1, 13 December 2026. Proposed owner, API platform team.
Catalogue `integration-apim-standard`. Azure plan, deployment and recovery tests are **NOT RUN**.

**Choose a new, unused service name.** The pinned provider removes APIs and products during creation.
Freeze other writers until the build finishes. Purging the service destroys the recovery option.

## Use this pattern?

Use this for teams testing synchronous application programming interfaces (APIs) in one trust boundary.
The [module](../../../infra/terraform/modules/integration/api-management/README.md)
creates one classic Developer unit in internal virtual network mode, a system-assigned identity and gateway log routing.
The [tier comparison](https://learn.microsoft.com/en-us/azure/api-management/api-management-features)
lists no service level agreement or zone redundancy for Developer.

API owners supply their own APIs, policies and backends. The module creates no consumer access, backend grants, private endpoint or AI gateway.
Compare the [integration options](../../tech-select-guide/technology-selection-guide-integration.md)
and decisions APM-D01 to APM-D05 in the [reference architecture](../../reference-architectures/integration/azure-api-management-platform.md).

| Do not use it when | Why | Instead |
| --- | --- | --- |
| A production workload depends on it | This tier can interrupt calls during changes and cannot scale out | Design a production tier with adequate capacity, zones where available and a deletion lock |
| Internet clients need access | The gateway accepts private traffic only | Review a separate edge design with web application firewall protection |
| Teams need incompatible permissions | A shared identity could reach another team's backend | Separate the services and their policy administration |
| A service already exists | Creating over it risks identity and configuration loss | Use the attachment contract below after checking compatibility |

Price the running unit, gateway log ingestion and retention, Defender for APIs, backup storage and connectivity.
Budget for a second unit in a separate service during restore tests. Reject an uncosted proof.

### What you supply

Use the [API Management example](../../../infra/terraform/examples/api-management/). Supply values outside source control.

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `location`, `name` | Test subscription, existing group, compatible region and unused service name | Platform |
| `publisher_name`, `publisher_email` | Accountable publisher and monitored mailbox | Service owner |
| `tags` | Approved, non-blank `owner`, `environment` (`dev` or `test`), `cost_centre` and `data_classification` | Cost owner |
| `subnet_id`, `log_analytics_workspace_id` | Resource IDs for the injection subnet and monitored workspace | Network and operations |
| Deployer identity | Manage this service and diagnostics, read workspace, join subnet, manage sample APIs and products, read tenant access secrets | Access administrator |
| State backend | AzureRM with Microsoft Entra authentication, restricted state container and unique key per test | Platform |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Service identity or location | Replacement changes the system identity and can break backend grants | Review the [provider resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/api_management). Migrate in parallel |
| New service or concurrent API imports | The [creation code](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/apimanagement/api_management_resource.go) can remove revisions and product subscriptions | Reserve the name, isolate state and wait for service acceptance before importing APIs |
| Service deletion | [Soft delete](https://learn.microsoft.com/en-us/azure/api-management/soft-delete) gives up to 48 hours for recovery. Purging ends that window | Keep provider auto-purge and automatic recovery off. Require owner review of any replacement |
| Subnet change or exit from Internal mode | [Provider replacement](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/apimanagement/api_management_resource.go#L90-L106) can lose APIs and identity grants | Reject replacement. Provision a second service, migrate and verify APIs and grants, then switch DNS with a rollback window |

## Logical diagram

Follow a test call from the client to the gateway, then to the separately secured backend.
The diagram shows the proposed test configuration, version 0.1, owned by the API platform team.

![Private test caller reaching an internal gateway, with a separate authenticated backend connection and gateway logs](../../diagrams/apim-standard.drawio.svg)

[Editable diagram](../../diagrams/apim-standard.drawio). The network team supplies the subnet, routes and Domain Name System (DNS).
Reaching the gateway says nothing about backend permissions or connectivity.

## Assumptions, dependencies and constraints

The test subscription already has a private network and an authorised recovery destination.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| [Injection subnet](https://learn.microsoft.com/en-us/azure/api-management/virtual-network-injection-resources) | Network | Use a dedicated, undelegated subnet of /29 or larger in the same subscription and region. Allow space for maintenance |
| [Required network rules](https://learn.microsoft.com/en-us/azure/api-management/virtual-network-reference) | Network | Attach a network security group. Allow approved clients on TCP 443 and ApiManagement on 3443. Developer needs no AzureLoadBalancer rule on 6390. Reassess before any tier change. Validate outbound rules and return routes |
| [Internal DNS](https://learn.microsoft.com/en-us/azure/api-management/api-management-using-with-internal-vnet) | Network | Resolve each required host name to the private address. Never take over the shared `azure-api.net` zone |
| [Classic injection restriction](https://learn.microsoft.com/en-us/azure/api-management/private-endpoint) | Security | Record why a private endpoint cannot coexist here. Obtain a dated GR-001 decision covering this setting, management traffic and compensating controls |
| [Backend access](https://learn.microsoft.com/en-us/azure/api-management/breaking-changes/trusted-service-connectivity-retirement-march-2026) | Backend owner | Prove private DNS, routing, certificate trust and permission for the gateway identity. Never depend on the retired gateway firewall bypass |
| [Backup and restore](https://learn.microsoft.com/en-us/azure/api-management/api-management-howto-disaster-recovery-backup-restore) | Recovery owner | Confirm same-tier restore capacity and firewalled Blob storage with trusted services. Obtain the Blob standard and GR-001 exceptions first |

### Attaching a downstream API

Pass `service_id` as the existing service resource ID through the approved deployment inventory.
Verify its subscription, group and name against the intended service before writing. Keep downstream state separate.
The downstream owner supplies an API identifier, revision, backend audience and reviewed policy XML.

| Output or contract | Consumer action |
| --- | --- |
| `name`, `resource_group_name` | Supply `api_management_name` and `resource_group_name` to [the API policy resource](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/api_management_api_policy). Use the intended API identifier for `api_name` |
| `gateway_url`, `private_ip_addresses` | Test the resolved host and certificate from the approved network |
| `principal_id` | Authorise the [system identity](https://learn.microsoft.com/en-us/azure/api-management/api-management-howto-use-managed-service-identity) only for its required backend operations |
| `xml_content` | Give one owner control of the API policy. Keep [parent rules](https://learn.microsoft.com/en-us/azure/api-management/api-management-howto-policies) with `<base />` first in each section. Inspect the effective revision |

An AI gateway can use this interface only after checking tier and policy support.
Do not replace the service, change global rules, read the whole state or couple sibling modules.

## Build it

Azure steps are untested. These commands are for an authorised operator after dependency checks and cost approval.

1. Verify the decisions above and the selected subscription. Set `BACKEND_FILE` and `INPUT_FILE` to absolute, protected paths. Stop if either points at shared workload state.
2. Run `terraform init -input=false -backend-config="$BACKEND_FILE"` in the example, then `terraform validate`. Confirm AzureRM 4.81.0 and the intended state key.
3. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out=trial.tfplan` and `terraform show trial.tfplan` privately. Reject replacement, unexpected deletes, public gateway mode, weak protocols or missing tags.
4. Check the saved plan against the requirements below. Verify the internal subnet and rules independently. The provider's public network flag alone cannot establish gateway exposure.
5. Run `terraform apply -input=false trial.tfplan` only for that reviewed plan. Expect the service, system identity and diagnostic destination. Stop other writers on partial failure.
6. Disable the unused portal through [the service update operation](https://learn.microsoft.com/en-us/rest/api/apimanagement/api-management-service/update?view=rest-apimanagement-2024-05-01). Confirm the status by reading it back before admitting callers.
7. Follow the [runbook](../../runbooks/api-management.md) for private name resolution, security checks, API attachment, alerts and recovery. Require both allowed and refused calls.

## Requirement inheritance

The [API Management standard](../../standards/api-management.md) applies. Inheritance describes work to do.
See the [guardrail register](../../standards/all-resources/coverage.yaml) for the limits of automation.

| ID | Disposition | Reason |
| --- | --- | --- |
| APIM-STD-001 | Inherited | Restrict Developer to tests. The module accepts only `dev` or `test` environment tags |
| APIM-STD-002 | Inherited | Internal injection only. Independently test denial from outside |
| APIM-STD-003 | Inherited | API owner enforces OAuth 2.0 and refuses key-only callers. No broad client keys |
| APIM-STD-004 | Inherited | Authorise the system identity and attach a managed identity policy to each backend call |
| APIM-STD-005 | Inherited | API owner uses no inline secrets and keeps secret named values in Key Vault |
| APIM-STD-006 | Inherited | The module turns off legacy protocols and the configurable weak ciphers |
| APIM-STD-007 | Inherited | The module routes `GatewayLogs` to your workspace. Operators check that records arrive |
| APIM-STD-008 | Inherited | Security enables Defender for APIs and onboards REST APIs in stages. No exemption assumed |
| APIM-STD-009 | Inherited | API owners keep releases and settings in source control |
| APIM-STD-010 | Not applicable | Production is excluded from this test profile |
| APIM-STD-011 | Inherited | Tag the instance. This profile has no private endpoint |
| APIM-STD-012 | Inherited | The module turns tenant access off. Whether that is the direct management API was not confirmed |
| APIM-STD-013 | Not applicable | This profile refuses production. A production design must meet this |
| APIM-STD-014 | Not applicable | Developer offers no zone redundancy |
| APIM-STD-015 | Not applicable | This profile is classic Developer, not a v2 tier |
| APIM-STD-016 | Not applicable | Developer offers no zone redundancy, so none is turned on |
| APIM-STD-017 | Not applicable | Classic internal injection has no private endpoint. A private endpoint design must meet this |
| APIM-STD-018 | Not applicable | Classic internal injection has no private endpoint. A private endpoint design must meet this |
| APIM-STD-019 | Not applicable | Classic internal injection has no private endpoint. A private endpoint design must meet this |
| APIM-STD-020 | Inherited | The module injects the service into your subnet in internal mode. Network and backend owners prove routes and DNS to each private backend |
| APIM-STD-021 | Inherited | The backend owner limits access to the gateway. The module changes no backend |
| APIM-STD-022 | Not applicable | No internet client is allowed. An exception for internet clients must meet this |
| APIM-STD-023 | Inherited | API and security owners keep the all-access key out of client apps |
| APIM-STD-024 | Inherited | The API owner scopes each issued subscription to a product or an API |
| APIM-STD-025 | Inherited | The module creates the system-assigned identity and no Key Vault grant. The API owner configures each reference to use it |
| APIM-STD-026 | Inherited | The identity owner applies Conditional Access to administrators |
| APIM-STD-027 | Inherited | The access administrator grants operator roles. The module grants none |
| APIM-STD-028 | Inherited | The API owner rotates subscription keys at your interval |
| APIM-STD-029 | Not applicable | The module configures no custom domain. A design that adds one must meet this |
| APIM-STD-030 | Inherited | The API owner keeps secrets out of policy text |
| APIM-STD-031 | Inherited | The API owner keeps certificate chain and name validation on for each backend |
| APIM-STD-032 | Inherited | The API owner lists only `https` or `wss` on each API |
| APIM-STD-033 | Not followed | The module configures no TLS 1.3 setting, and this pattern does not check it |
| APIM-STD-034 | Inherited | Operators create and test the capacity alert. The module creates no alert |
| APIM-STD-035 | Inherited | Operators create and test the request error alert. The module creates no alert |
| APIM-STD-036 | Inherited | Operators create Resource Health and Service Health alerts |
| APIM-STD-037 | Inherited | Security onboards APIs to Defender for APIs in stages |
| APIM-STD-038 | Inherited | The API owner adds content and parameter validation |
| APIM-STD-039 | Inherited | The API owner sets rate limits and quotas |
| APIM-STD-040 | Inherited | The API owner keeps `<base />` in every policy section |
| APIM-STD-041 | Not applicable | Production is excluded from this test profile |
| APIM-STD-042 | Inherited | The recovery owner tests restore or redeploy at your interval. No test is recorded |
| APIM-STD-043 | Inherited | Developer tier applies. The operator backs up more often than every 30 days. The module creates no backup |
| APIM-STD-044 | Inherited | The runbook gives recovery steps. The service owner names who recovers or purges |
| APIM-STD-045 | Not applicable | This profile creates no instance lock |
| APIM-STD-046 | Not applicable | This profile has no private endpoint |
| APIM-STD-047 | Inherited | Operator disables the portal (step 6). The module does not |
| APIM-STD-048 | Inherited | The module turns on the sign-in redirect for anonymous visitors |
| APIM-STD-049 | Inherited | The module turns sign-up off |
| APIM-STD-050 | Not applicable | This profile treats the portal as unused and disables it. If you use it, meet this first |
| APIM-STD-051 | Not applicable | This profile treats the portal as unused and disables it. If you use it, meet this |
| APIM-STD-052 | Inherited | Operator confirms the platform version is `stv2`. The module does not set it |
| APIM-STD-053 | Inherited | Operator confirms network line of sight, then sets the property. The module does not set it |
| APIM-STD-054 | Inherited | The module sends gateway logs to Azure Monitor. Operators move any other reports there |
| APIM-STD-055 | Inherited | Operator sets the minimum control plane API version. The module does not set it |
| APIM-STD-056 | Inherited | The platform owner assigns the built-in definitions. This repository assigns none |
| APIM-STD-057 | Inherited | Where teams share the gateway, the cost owner sets quotas and chargeback |
| APIM-STD-058 | Not applicable | Production is excluded from this test profile |

## Run it

The platform team operates the service. API owners maintain policy history and load-test expected peaks.
Use the [untested runbook](../../runbooks/api-management.md) and [metric definitions](https://learn.microsoft.com/en-us/azure/api-management/monitor-api-management-reference).

| Alert | Signal | Note |
| --- | --- | --- |
| Sustained load | Average `Capacity`, `Duration` and `BackendDuration` | Review policy cost and backend latency before reducing demand |
| Refused or failed calls | `Requests` by gateway and backend response category | Test the alert route and confirm [gateway logs](https://learn.microsoft.com/en-us/azure/api-management/monitor-api-management) arrive |

| Well-Architected pillar | Change | How to do it safely |
| --- | --- | --- |
| Reliability | Recover a damaged service | Restore to another Developer service and compare revisions before cutover |
| Security | Policy, route or identity | Test a new revision with valid and denied calls. Revert if either fails |
| Cost Optimization | Extend a trial | Reprice the unit, Defender and log retention against remaining budget |
| Operational Excellence | Change a log destination | Correlate fresh gateway events and test notifications |
| Performance Efficiency | [Defender onboarding](https://learn.microsoft.com/en-us/azure/api-management/protect-with-defender-for-apis) | Watch capacity after each group. Pause on sustained degradation |

## Gaps and limits

No matching service-specific Checkov, Open Policy Agent tests or Azure Policy definitions exist here for GR-001, GR-002 or GR-003.
No enforcement, live price, source approval or recovery time is established. Keep plans and state private because tenant access keys can appear there.

## Sources

- [Recommended network decision](../../standards/decisions/0001-hub-spoke-private-link-networking.md), [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md).
- Supporting standards cover [networks](../../standards/virtual-network.md), [inspection](../../standards/network-security-inspection.md), [identity](../../standards/managed-identity.md), [Key Vault](../../standards/key-vault.md), [Blob backup storage](../../standards/blob-storage.md), [monitoring](../../standards/azure-monitor.md) and [Log Analytics](../../standards/log-analytics.md).
- [Provider deletion defaults](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/guides/features-block) and [candidate claim evidence](../../../sources/claims/apim-standard.yaml).
