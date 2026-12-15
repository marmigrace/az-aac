---
type: pattern
maturity: buildable
sources_checked: null
review_by: 2027-06-08
---

# Private event streaming with Azure Event Hubs

Buildable, version 0.5, 2026-12-09. Owner role: platform owner (recommended, not
appointed). The test kit passed an Azure component run on 2026-12-11
([evidence](../../../infra/tests/azure/event-hubs/evidence-2026-12-11.md), commit
`b7f4148`, torn down after test), while private client traffic and the
[12 December diagnostics exercise](../../../infra/tests/azure/event-hubs/evidence-2026-12-12-diagnostics.md)
remain open. Buildable means the Terraform, tests and partial controls exist.
It does not mean proven end to end in Azure.

## Use this pattern?

You get one Event Hubs namespace, its event hubs, consumer groups and a private
endpoint. The
[Terraform module](../../../infra/terraform/modules/integration/event-hubs/README.md)
wraps the Azure Verified Module `avm-res-eventhub-namespace` 0.2.0. It turns off
public network access and shared access signature (SAS) keys. It requires
Transport Layer Security (TLS) 1.2 and tags both resources. It also puts a
`CanNotDelete` lock on the namespace
([GR-001](../../standards/all-resources/GR-001-network-isolation.md),
[GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md),
[GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md)). The
namespace gets a system-assigned identity with no roles.

Do not rely on the network rules default action to block the public path. Public
network access set to `Disabled` does that. The module sends default action
`Allow`, because Microsoft says
[`Deny` has no effect without an IP or network rule](https://learn.microsoft.com/azure/event-hubs/event-hubs-ip-filtering)
(unverified here: no recorded claim). The earlier version sent `Deny`, and the
test deployment read back `Allow`. An approved public path needs `Deny` and at
least one IP or network rule.

You do not get a subnet, DNS zone, role assignments, diagnostic setting, alerts
or checkpoint store. You also get no stream processing, event schemas, consumers
or
[built-in dead-letter queue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-event-hubs).
Changing the module's settings needs architecture review.

Use it for a time-ordered event stream that several consumers read
independently, over a private network path. See the
[integration selection guide](../../tech-select-guide/technology-selection-guide-integration.md).
`EH-STD` numbers are requirements in the
[Event Hubs resource standard](../../standards/event-hubs.md).

| Do not use it when | Why | Instead |
| --- | --- | --- |
| You need per-message settlement, per-subscriber routing of state changes or long-term storage | A stream is read by position and is [not a long-term store](https://learn.microsoft.com/azure/reliability/reliability-event-hubs) | [Service Bus](../../reference-architectures/integration/azure-service-bus-messaging-platform.md), [event distribution](event-grid-event-distribution.md) or a data store. Capture is the feature that copies events to storage |
| A client can only use SAS keys, or needs a public path | The module hard-codes both off, so that client cannot use this module at all | Another way to deploy, with an approved exception (EH-STD-004 for SAS, GR-001 for a public path). Fix connection failures in DNS or routing, not with public access |
| Your baseline needs TLS 1.3 | The module fixes 1.2 and cannot select 1.3 | Another way to set it, or an approved exception to use 1.2 |

Estimate capacity hours,
[ingress events on Standard](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-quotas),
the private endpoint, logs and the checkpoint store.

### What you supply

Two roles need a definition. The **data owner** is the person who accepts loss of
events and approves any retention reduction or removal. The **governance owner**
is the person who sets the tag values. Both are adopter input. No one is
appointed here.

These are the variables of the
[single-service root](../../../infra/terraform/examples/event-hubs/README.md),
plus two things it needs. The module's
[variables.tf](../../../infra/terraform/modules/integration/event-hubs/variables.tf)
holds the validation rules.

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id` (root only), `resource_group_name`, `location` | Target subscription, existing resource group and region | Platform owner |
| `name` | 6 to 50 letters, numbers or hyphens. Starts with a letter and does not end with a hyphen | Platform owner |
| `tags` | Non-blank `cost_centre`, `owner`, `environment` and `data_classification` | Governance owner |
| `sku`, `capacity` | `Standard` with 1 to 40 throughput units (TUs), or `Premium` with [1, 2, 4, 6, 8, 10, 12 or 16 processing units (PUs)](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-scalability) | Platform owner |
| `event_hubs` | At least one entry, keyed by hub name: 1 to 256 letters, numbers, `.`, `-` or `_`, with a letter or number at each end | Workload owner |
| `partition_count` and `message_retention_days`, per hub | Standard: 1 to 32 partitions and 1 to 7 days. Premium: 1 to 100 partitions and 1 to 90 days | Workload owner. The data owner approves any retention reduction |
| `consumer_groups`, per hub | Optional. One per independent consumer application, 1 to 50 of the same characters. Not `$Default` | Workload owner |
| `private_endpoint_subnet_id`, `private_dns_zone_id` | IDs of an existing subnet in `location` and an existing `privatelink.servicebus.windows.net` zone (the Azure public cloud name) | Network owner |
| `lock` | Default: a `CanNotDelete` lock on the namespace (EH-STD-009). `lock = null` fails the EH-STD-009 policy rule, and no recorded-exception route exists yet (see [Gaps and limits](#gaps-and-limits)). Lifting the lock to remove a namespace is a temporary manual action by the person you name as who may lift it. It is not an EH-STD-009 exception. On an existing deployment, the first plan after upgrading adds the lock and replaces nothing. As confirmed in the 11 December test run, the lock can refuse `terraform destroy` part way through with `ScopeLocked`, so teardown lifts the lock out-of-band before Terraform destroys the remaining resources. Only the EH-STD-011 policy check on a saved plan stops a Terraform destroy or replacement before apply. See the [module README](../../../infra/terraform/modules/integration/event-hubs/README.md#the-lock) | Platform owner |
| `maximum_throughput_units` | Default null. A value turns on auto-inflate, which raises TUs automatically. Standard only, from `capacity` to 20 (Azure limit 40) | Platform owner |
| `trusted_service_access_enabled` | Default false. True only with an approved exception (EH-STD-003) | Identity and security owner |
| `enable_telemetry` | Default false. Azure Verified Module usage telemetry | Platform owner |
| Deployer identity | Rights to create the resources and the lock. Locks need [`Microsoft.Authorization/locks/*`](https://learn.microsoft.com/azure/azure-resource-manager/management/lock-resources#who-can-create-or-delete-locks), which Owner and User Access Administrator include. Other roles are not defined here | Identity and security owner |
| State backend | An approved remote backend, with separate state for each namespace | Platform owner |

Replace every value in this example:

```hcl
event_hubs = {
  evh-example = {
    partition_count        = 4
    message_retention_days = 7
    consumer_groups        = ["evhcg-example"]
  }
}
```

Also supply data classification and residency, peak event rates, payload size,
recovery time and point objectives, alert thresholds, approvers and an
escalation path.

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| `sku`, `name`, `location`, `resource_group_name` | A change [replaces the namespace](../../../infra/terraform/modules/integration/event-hubs/README.md#changing-the-tier-can-delete-your-events) and deletes its event hubs, consumer groups and events. [Standard cannot migrate to Premium](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-premium-overview) | Do not edit these on an existing namespace. Build a second one with its own separate state, move clients, drain or copy events, then remove the old one |
| `event_hubs` keys and consumer groups | Removing or renaming one destroys it, including a hub's events (inferred from code, untested) | Reject plans that destroy them |
| Partitions | [Fixed on Standard](https://learn.microsoft.com/azure/event-hubs/event-hubs-features#architecture). Premium can only increase them, which [remaps keys](https://learn.microsoft.com/azure/event-hubs/dynamically-add-partitions) and can break ordering. Order holds [only within a partition](https://learn.microsoft.com/azure/reliability/reliability-event-hubs) | Allow at least one per parallel consumer instance. [Size them first](../../reference-architectures/integration/azure-event-hubs-streaming-platform.md#tier-and-partition-choices) |
| Retention | Events go when it expires, read or not. A change [also applies to existing events](https://learn.microsoft.com/azure/event-hubs/event-hubs-features) | Cover your longest consumer outage and replay window |
| Zone redundancy | It cannot be enabled on an existing namespace that lacks it. Basic, Standard and Premium are [zone redundant automatically in supported regions](https://learn.microsoft.com/azure/reliability/reliability-event-hubs). Dedicated must request it at cluster creation, with at least three capacity units | Choose the region first. The [Well-Architected guide](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-event-hubs) disagrees on tiers, so confirm after deployment |
| Customer-managed keys and double encryption | Keys need [Premium or Dedicated and a new or empty namespace](https://learn.microsoft.com/azure/event-hubs/configure-customer-managed-key). [Double encryption cannot be added later](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-event-hubs) | This module applies neither. If you need them, deploy another way |
| Deletion | We found [no documented restore](../../runbooks/event-hubs.md#deleted-namespace). The lock does not protect data. It can refuse a destroy part way through with `ScopeLocked` (seen in a test deployment), so do not rely on it to stop a destroy or replacement | Reject plans that replace or destroy. Only the EH-STD-011 policy check on a saved plan stops them |

To choose a tier, see
[tier and partition choices](../../reference-architectures/integration/azure-event-hubs-streaming-platform.md#tier-and-partition-choices).
The module does not check
[quotas](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-quotas)
for event hubs per namespace, consumer groups per hub or total Premium
partitions.

## Logical diagram

**Private event streaming with Azure Event Hubs, logical view.** Maturity:
buildable. Version 0.5, 2026-12-09, platform owner.
[Source](../../diagrams/private-event-hubs-logical.mmd). Related:
[reference architecture](../../reference-architectures/integration/azure-event-hubs-streaming-platform.md)
and [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
(recommended, not accepted).

```mermaid
flowchart LR
  producers["External: producers"]
  consumers["External: consumers and checkpoint store"]
  identity["External: Microsoft Entra ID and role assignments"]
  subgraph subnet["Trust boundary: private endpoint subnet (external)"]
    pe["In code: private endpoint"]
  end
  subgraph service["Trust boundary: Event Hubs service, outside the subnet"]
    ns["In code: namespace with system-assigned identity<br/>public network access and local auth disabled"]
    hub["In code: event hubs, partitions and consumer groups"]
  end
  dns["External: private DNS zone"]
  producers -->|"send"| pe
  consumers -->|"receive"| pe
  pe -->|"Private Link"| ns
  ns -->|"contains"| hub
  producers -->|"get token"| identity
  consumers -->|"get token"| identity
  producers -.->|"resolve name"| dns
  consumers -.->|"resolve name"| dns
  classDef incode stroke-width:4px
  classDef external stroke-width:1px,stroke-dasharray:5 5
  class pe,ns,hub incode
  class producers,consumers,identity,dns external
```

Legend: "In code" is what the module is designed to configure. "External" comes
from someone else. Subgraphs are trust boundaries. In words, clients resolve the
name, get a token and connect through the private endpoint to the namespace.

## Assumptions, dependencies and constraints

This pattern assumes one region and clients that can use Microsoft Entra ID.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| Terraform 1.9 or later (below 2.0), AzureRM 4.12 or later (below 5.0) and AzAPI 2.12 or later (below 3.0) | Platform owner | The local checks in step 1 pass |
| A subnet in `location` meeting the [Virtual Network standard](../../standards/virtual-network.md), the `privatelink.servicebus.windows.net` zone, zone links and routes | Network owner | The namespace name resolves to a private address from every client network |
| Client outbound ports: [Advanced Message Queuing Protocol (AMQP) 5671 and 5672, HTTPS 443, Kafka 9093](https://learn.microsoft.com/azure/event-hubs/event-hubs-faq#what-ports-do-i-need-to-open-on-the-firewall). Microsoft Entra tokens also need 443 | Network owner | Send and receive from each client network |
| Client identities with the `Azure Event Hubs Data Sender` or `Azure Event Hubs Data Receiver` [role](https://learn.microsoft.com/azure/event-hubs/authorize-access-azure-active-directory) | Identity and security owner | Allowed access works and wrong-role access fails |
| [Current SDKs](../../reference-architectures/integration/azure-event-hubs-streaming-platform.md#applicability-and-boundaries) in clients | Workload owner | Test each library and protocol you use |
| A checkpoint store with its own network, identity and recovery design ([Blob Storage standard](../../standards/blob-storage.md) if used) | Workload owner | A restarted consumer resumes correctly |
| A monitored log destination and alert recipients | Monitoring owner | Logs and alerts arrive |
| Azure services that send to this namespace. [Private endpoints can block them](https://learn.microsoft.com/azure/event-hubs/private-link-service). [Diagnostic settings need the trusted-services bypass](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings) | Identity and security owner | See [Gaps and limits](#gaps-and-limits) before relying on it |

## Build it

Steps 1 to 3 were exercised in the
[11 December Azure component test](../../../infra/tests/azure/event-hubs/evidence-2026-12-11.md).
Steps 4 to 8 (zone readback, data roles, diagnostics, alerts and private client
traffic) remain untested, and the
[12 December diagnostics exercise](../../../infra/tests/azure/event-hubs/evidence-2026-12-12-diagnostics.md)
was blocked without a private client. No commands are supplied for backend
setup, role assignments, diagnostics or alerts.

1. **Prepare.** Agree the inputs and decisions. Check
   [quotas](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-quotas),
   including message size. Run these in `infra/terraform/examples/event-hubs/`.
   It worked if all pass. They use mock providers.

   ```sh
   terraform init -backend=false
   terraform validate
   terraform test
   ```

2. **Plan and check.** Put the values from "What you supply" in a
   `terraform.tfvars` file that is kept out of git. `subscription_id` goes in
   that file too. Configure the backend, initialise and save the plan.

   ```sh
   terraform plan -var-file=terraform.tfvars -out=<file>
   terraform show -json <file> > plan.json
   ```

   - It worked if the plan creates the namespace, each event hub and listed
     consumer group, the private endpoint and the lock.
   - Reject a plan that replaces or destroys a namespace or event hub
     (EH-STD-011). A policy rule rejects both cases. The data owner's approval is
     your input, and
     [the policy page](../../../infra/policy-as-code/EventHubs.md#requirement-controls)
     says how it is recorded. Reject a plan that removes a consumer group unless
     the data owner approves. No policy rule checks this.
   - Reject any reduction of `message_retention_days` that the data owner has not
     approved.
   - Run the policy checks on `plan.json` from the repository root. The
     [policy page](../../../infra/policy-as-code/EventHubs.md) has the
     approved-removals form. A plan with no matching resource also passes, so
     confirm the namespace is in the plan.

     ```sh
     checkov -f plan.json --framework terraform_plan \
       --external-checks-dir infra/policy-as-code/checkov/event-hubs/checks \
       --check 'CKV_AAC_*' --skip-download
     opa eval --input plan.json --data infra/policy-as-code/opa \
       --fail-defined 'data[_].guardrails.deny[_]'
     ```

   - Both files are sensitive. Never commit them, state or real IDs.

3. **Apply that file** once authorised under the
   [promotion gates](../../reference-architectures/integration/azure-event-hubs-streaming-platform.md#promotion-gates-and-acceptance).
   It worked if the namespace, private endpoint and lock exist.

   ```sh
   terraform apply <file>
   ```

4. **Confirm
   [zone redundancy](https://learn.microsoft.com/azure/reliability/reliability-event-hubs#configure-availability-zone-support).**
   It worked if `zoneRedundant` is `true`. If it is `false`, stop before sending
   data.
5. **Assign data roles** at the narrowest scope that works: namespace, event hub
   or consumer group. The `id` output gives the namespace scope and
   `event_hub_ids` gives the hub scopes. The portal cannot assign at consumer
   group scope.
6. **Create a diagnostic setting** to a monitored workspace (EH-STD-006). Logs
   are
   [not collected without one](https://learn.microsoft.com/azure/event-hubs/monitor-event-hubs).
   Include `DiagnosticErrorLogs`, plus `ApplicationMetricsLogs` and
   `RuntimeAuditLogs` (EH-STD-016) on Premium.
   - Use the root's `id` output as the namespace to attach it to.
   - It worked if records arrive. They
     [should start within 90 minutes](https://learn.microsoft.com/en-us/azure/azure-monitor/data-collection/diagnostic-settings).
7. **Create the throttling and consumer lag [alerts](#run-it)**
   (EH-STD-018, EH-STD-010, EH-STD-019).
   Read on 2026-12-09 in the
   [monitoring data reference](https://learn.microsoft.com/en-us/azure/event-hubs/monitor-event-hubs-reference),
   not a recorded source check:
   throttling is a metric alert on `ThrottledRequests`. No tier has a consumer
   lag metric. On Premium and Dedicated, lag is the `ConsumerLag` field of the
   `ApplicationMetricsLogs` log category. It needs the step 6 diagnostic setting
   and a log search alert, which must also fire when no records arrive. Standard
   has no lag signal. Our recommendation, not Microsoft guidance, is that the
   consumer emits its own lag metric. This pattern does not supply that. It
   worked if each alert reaches a responder.
8. **Test**, then rehearse the [runbook](../../runbooks/event-hubs.md) outside
   production. It worked if every result matches.

   | Test | Expected result |
   | --- | --- |
   | Resolve the namespace name from a client network | A private address |
   | Send and receive with each client library and protocol, including Kafka if used | Both succeed |
   | Use SAS, then a wrong role | Both refused |
   | From a network with no private path to the namespace, make a real request. DNS and TCP can [still succeed](https://learn.microsoft.com/azure/event-hubs/private-link-service) | Refused |
   | Make a real request below TLS 1.2, because [a handshake alone can look accepted](https://learn.microsoft.com/azure/event-hubs/transport-layer-security-configure-minimum-version#test-the-minimum-tls-version-from-a-client) | Rejected |
   | Restart a consumer | No duplicate side effects |
   | Delete a disposable, non-production namespace that has the lock, by Azure CLI or portal | Refused |

## Requirement inheritance

"Inherited" means the module or this pattern carries the requirement, not that it
is met. All are recommended, not accepted.

Inherited with no further note: EH-STD-001, EH-STD-004, EH-STD-005, EH-STD-007,
EH-STD-008.

| ID | Disposition | Reason |
| --- | --- | --- |
| EH-STD-002 | Inherited | The module creates the private endpoint. You supply the subnet, zone, links and routes. |
| EH-STD-003 | Inherited | The module defaults the bypass to off. Keep it off without an approved exception. |
| EH-STD-006 | Inherited | You do it (step 6): create the diagnostic setting. |
| EH-STD-009 | Inherited | The module creates the lock by default. A plan with `lock = null` fails the policy rule, and no recorded-exception route exists yet. |
| EH-STD-010 | Inherited | You do it on Premium and Dedicated (step 7): create a consumer lag alert. No tier has a lag metric. The lag log category is the source. |
| EH-STD-011 | Inherited | A policy rule rejects a plan that deletes or replaces the namespace. The reason is a repository position. No Microsoft page says whether deleted events can be recovered. Event Hubs is [not a database, and Capture is the archive](https://learn.microsoft.com/en-us/azure/event-hubs/event-hubs-features). The data owner's approval is your input, recorded as the [policy page](../../../infra/policy-as-code/EventHubs.md#requirement-controls) describes. |
| EH-STD-012 | Not applicable | The module turns public network access off and has no input that opens a public path. A design that opens one must set this. |
| EH-STD-013 | Not applicable | The module turns public network access off and has no input for IP or virtual network rules. A design that opens a public path must add them. |
| EH-STD-014 | Inherited | The module attaches your private DNS zone to the endpoint in a zone group. The network owner creates the zone and its links, and checks resolution. |
| EH-STD-015 | Inherited | The module creates no role assignments. The identity and security owner assigns them (step 5). |
| EH-STD-016 | Inherited | Premium and Dedicated only. You do it (step 6): include `RuntimeAuditLogs` in the diagnostic setting. The module creates no diagnostic setting. |
| EH-STD-017 | Inherited | The module puts your `tags` on the private endpoint. |
| EH-STD-018 | Inherited | You do it (step 7): create a metric alert on `ThrottledRequests` with an action group. The module creates no alert. |
| EH-STD-019 | Inherited | Premium and Dedicated only. You do it (step 7): the lag alert must also fire when no records arrive. |
| EH-STD-020 | Inherited | Standard only. The monitoring owner records how lag is watched. No platform signal exists, and this pattern supplies no substitute. |
| EH-STD-021 | Inherited | The rule filed as `EH-STD-011` also rejects a plan that deletes or replaces an event hub. The data owner's approval is recorded the same way. |
| EH-STD-022 | Inherited | The platform owner chooses a region with availability zones and confirms `zoneRedundant` (step 4). The module does not check the region. |
| EH-STD-023 | Not followed | The module applies no customer-managed key. If your data classification calls for one, deploy another way or record why platform-managed keys meet it. |
| EH-STD-024 | Not applicable | This pattern sets no customer-managed key, so it uses no key vault. A design that adds a key must meet this. |
| EH-STD-025 | Inherited | The workload owner keeps producers from addressing a partition directly. The module cannot check producer code. |
| EH-STD-026 | Inherited | The module turns auto-inflate on only when you give `maximum_throughput_units`, so a maximum is always set. Standard only. |
| EH-STD-027 | Not applicable | This pattern sets up no geo-replication or geo-disaster recovery. A design that adds either must meet this. |
| EH-STD-028 | Not applicable | This pattern sets up no geo-disaster recovery. A design that adds it must meet this. |
| EH-STD-029 | Not applicable | This pattern sets up no geo-replication. A design that adds it must meet this. |
| EH-STD-030 | Inherited | The workload owner checks client libraries. The module cannot check application code. |
| EH-STD-031 | Inherited | The workload owner supplies the checkpoint store. This pattern creates no storage. |
| EH-STD-032 | Inherited | The module does not turn on Capture. Where events must outlive retention, the data owner arranges a copy or records that loss is accepted. |
| EH-STD-033 | Not followed | This pattern designs neither geo-replication nor geo-disaster recovery. With a regional recovery target, the platform owner must design one. |
| EH-STD-034 | Inherited | Where the data classification calls for a customer-managed key, choose `sku = "Premium"` or use Dedicated another way. The module applies no key. |

The [coverage register](../../standards/all-resources/coverage.yaml), entry
`integration/event-hubs`, records the partial GR-001 to GR-004 controls
(including GR-004 local authentication disabled, `EH-STD-004`).

## Run it

The workload owner owns checkpoints, retries and idempotent processing. The
platform owner watches capacity and errors and reviews role assignments.
Thresholds, recipients and who triggers recovery are your inputs.

| Alert | [Signal](../../runbooks/event-hubs.md#signals) | Note |
| --- | --- | --- |
| Throttling (EH-STD-018) | Metric alert on `ThrottledRequests`, also `QuotaExceededErrors` (read 2026-12-09, not a recorded check) | Split by `EntityName` and `OperationResult` |
| Consumer lag (EH-STD-010, EH-STD-019) | Premium and Dedicated: log search alert on `ConsumerLag` in `ApplicationMetricsLogs` (read 2026-12-09, not a recorded check), which also fires when no records arrive. Standard: no platform signal (same reading). The consumer emitting its own lag is our recommendation, and this pattern does not supply it | [No records does not mean no lag](../../runbooks/event-hubs.md#consumer-lag) |
| Authentication failures | See [Gaps and limits](#gaps-and-limits) | Not required by any EH-STD |
| Zone or region outage | [Azure Service Health](https://learn.microsoft.com/azure/reliability/reliability-event-hubs) | Microsoft does not notify you automatically |

Make every change through a saved, checked plan (step 2). Portal or CLI changes
can differ from state.

| Change | How to do it safely |
| --- | --- |
| Capacity | Change `capacity`, never `sku`. [Auto-inflate does not scale back down](https://learn.microsoft.com/azure/event-hubs/event-hubs-auto-inflate), so first set `capacity` to the current value, or the apply can reduce it |
| More partitions (Premium) | Get approval, keep `partition_count` in step, then restart event processor instances |
| Retention | The data owner approves any reduction. Do not shorten it during an incident. After a change outside Terraform, match `message_retention_days` before the next apply |
| Remove an event hub, consumer group or role assignment | The data owner approves any lost events. Removing a hub also needs the EH-STD-011 approval ([how it is recorded](../../../infra/policy-as-code/EventHubs.md#requirement-controls)). Lift the lock, then restore it. Lifting the lock is a temporary manual action by the person named as who may lift it, not an EH-STD-009 exception. It [blocks role assignment deletion](../../runbooks/event-hubs.md#deleted-namespace). [Child resources inherit it](https://learn.microsoft.com/azure/azure-resource-manager/management/lock-resources), so we infer it blocks removing hubs and groups too |

Who may lift the lock is your input. For recovery, use the
[operations and recovery runbook](../../runbooks/event-hubs.md). It is untested.
It uses the same role names as this pattern, plus an approver who authorises
changes.

## Gaps and limits

- **Diagnostic data sent into this namespace is untested.** Azure Monitor uses a
  SAS rule with Manage, Send and Listen permissions. We found no Microsoft
  statement that this works with SAS off. Do not turn SAS on without an approved
  exception.
- **EH-STD-009 has no recorded-exception route yet.** A plan with `lock = null`
  fails `EH_STD_009.rego` by design. Lifting the lock to remove a namespace is a
  temporary manual action, not an exception.
- **Authentication failures have no verified alert signal.** No EH-STD
  requires an alert for them. `UserErrors` split by `OperationResult` is an
  unverified substitute.
- **Not designed:** geo-replication (Premium and Dedicated), metadata
  geo-disaster recovery (copies no events or role assignments), Dedicated,
  Capture and Schema Registry. See
  [regional recovery](../../reference-architectures/integration/azure-event-hubs-streaming-platform.md#regional-recovery).
- **No procedure** covers decommissioning, poison events, replay from Capture or
  checkpoint store recovery.
- **No policy check** covers private endpoint existence, DNS or the
  trusted-services bypass. None is recorded for diagnostic logs or alerts. The
  lock (EH-STD-009) has a policy rule. The Azure Verified Module does not expose
  the lock, so three module test runs read only the input. The proof is
  `infra/policy-as-code/opa/tests/test_event_hubs_lock_plan.py`, which runs the
  rule on a hand-built plan with and without the lock. TLS 1.2 (EH-STD-005) has a planned-resource test.
- **No Azure Policy definition is assigned**, and no drift monitoring is set up.
- **No sizing, load test or cost estimate exists.**

## Sources

Microsoft statements link to their Microsoft Learn pages. Our answers to other
Microsoft recommendations are in the
[resource standard](../../standards/event-hubs.md#also-advised-by-microsoft).
