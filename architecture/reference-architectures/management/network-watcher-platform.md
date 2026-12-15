---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Network Watcher platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance. Draft, not deployed |
| Version | 0.2, replaces outline 0.1 |
| Domain | Management, with networking, security, data and governance dependencies |
| Owner | Network platform owner recommended. Appointment unverified |
| Last reviewed | 2026-12-08. Sources checked on that date during research for this document. No design review |

Azure Network Watcher is a set of tools to monitor and diagnose Azure networks
and to log their traffic. This design is for platform and network teams that run
virtual networks.

- **Decide:** regions, flow log retention, traffic analytics, paths to monitor
  and who may capture packets. See [key decisions](#variants-and-key-decisions).
- **Do next:** follow [get started](#get-started).
- **Must do:** every virtual network needs flow logs
  ([VNET-STD-004](../../standards/virtual-network.md)).
- **Act by 30 September 2027:** migrate any network security group (NSG) flow
  logs. See [retirements](#retirements-and-changes).
- **Do not delete** a Network Watcher instance without reading
  [regional instances](#regional-instances-and-lifecycle). It cannot be
  reverted.

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [OV] are listed under
[sources](#related-artefacts-and-sources).

## Problem

Teams that run virtual networks need to:

- find out why a connection fails
- watch important network paths
- keep a record of traffic.

Without a shared design, flow logging is patchy and diagnostic access is too
wide. Traffic records pile up with no owner. A retiring log type goes
unmigrated.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Reusable network monitoring and diagnostics | NW-SRC-002 | Authoring request. Not an approved requirements record |
| NSG flow logs retire on 30 September 2027 | [OV], [MIG] | Product retirement |
| Flow logs on every virtual network | [VNET-STD-004](../../standards/virtual-network.md) | Repository resource standard. It lists no exception |
| Documented and controlled network paths | NW-SRC-003, GR-001 | Repository guardrail |
| Protected and authenticated access to traffic data | NW-SRC-003, GR-002 | Repository guardrail |
| Cost metadata | NW-SRC-003, GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- operators can test and explain connectivity without building their own tools
- virtual networks have traffic records with a known retention
- failures on agreed paths raise alerts.

## Get started

Before you start, your organisation must supply:

- subscriptions and regions
- flow log retention
- whether to use traffic analytics, and which Log Analytics workspace
- paths to monitor
- incident contacts and owners.

Run the steps in order. The commands have not been tested in Azure. Replace each
`<value>`. Actions for each role are under
[identity and access](#identity-and-access).

1. List the instances. You need read access to Network Watcher [RB].

   ```azurecli
   az network watcher list --out table
   ```

   Expected: one instance in each region that has virtual networks [EN]. If one
   is missing, enable it with Network Watcher write access.
   The resource group must already exist [EN].

   ```azurecli
   az network watcher configure --resource-group <resource-group> --locations <region> --enabled
   ```

2. Register the `Microsoft.Insights` resource provider [VFLM]. You need the
   right to register providers on the subscription.

   ```azurecli
   az provider register --namespace Microsoft.Insights
   ```

   Expected: the provider status is **Registered** [VFLM].
3. Create the flow log storage account in the same region and tenant as the
   network. Do not use Premium [VFL]. Apply
   [the storage baseline](#flow-log-and-capture-storage). You need rights to
   create and configure storage accounts. Expected: the account meets the
   baseline, or each difference has an approved exception.
4. Grant the roles in [identity and access](#identity-and-access). You need
   rights to assign roles. Expected: an allowed task works and a denied task
   fails.
5. Create the flow log, following [VFLM]. You need the flow log actions.
   Set the retention your organisation chose. The command below does not set
   retention or traffic analytics. Here `<resource-group>` is the virtual
   network's resource group. If the storage account is in another group, give
   its resource ID as `<storage-account>` [VFLM].

   ```azurecli
   az network watcher flow-log create --location <region> --resource-group <resource-group> --name <flow-log-name> --vnet <virtual-network> --storage-account <storage-account>
   ```

   Expected: records arrive. Check them as in
   [check that flow records arrive](#check-that-flow-records-arrive).
6. For each connection monitor source that is an Azure VM or scale set, install
   the Network Watcher Agent extension, following [AG]. You need extension write
   access [RB]. Expected: the extension is listed on the VM or scale set.
   For each Arc-enabled on-premises source, enable the Azure Arc agent, then the
   Azure Monitor Agent [CM]. You can skip the Azure Monitor Agent install only if
   you create the connection monitor in the portal [CM].
7. Create a connection monitor for each agreed path, following [CM]. You need
   the connection monitor actions [RB]. Expected: each test shows **Pass**
   [CM].
8. Create a [metric alert](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/resource-manager-alerts-metric)
   on `ChecksFailedPercent` with an action group [CM]. Verify
   [permission](https://learn.microsoft.com/en-us/azure/azure-monitor/alerts/alerts-overview)
   to read the target and action group and write the alert in its resource group.
   The rule uses `Microsoft.Insights/metricAlerts`. Do not rely on the
   `alertRules` entry in [RB] alone. Interrupt an isolated test path and
   confirm the responder receives the alert. Restore connectivity and check
   the metric returns to its baseline.

## Scope

### Applicability

Network Watcher is for monitoring, diagnosing, viewing metrics and enabling or
disabling logs for Azure infrastructure as a service (IaaS). It is not designed
for platform as a service (PaaS) monitoring or web analytics [OV]. Use the
[Azure Monitor platform](azure-monitor-platform.md) for wider telemetry.

Regions, subscriptions, retention, targets and owners are adopter inputs. So is
any logging scope beyond the VNET-STD-004 baseline.

### Inclusions

- Regional Network Watcher instances
- Virtual network flow logs and traffic analytics
- Connection monitor and the diagnostic tools
- Their storage, access and operating boundaries.

### Exclusions

- Network design (see the
  [virtual network pattern](../../patterns/networking/virtual-network.md))
- Traffic inspection (see
  [network security and inspection](../networking/network-security-inspection-platform.md))
- Workload and application monitoring
- Security analytics over flow records
- Log Analytics workspace design.

### Backlog

Not designed. Priority and dates are TBD. None is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Terraform component for watcher, flow log storage and connection monitor | NW-OPEN-002 | Engineering role, TBD |
| Agree targets, owners and acceptance for the Network Watcher standard | NW-OPEN-001 | Architecture role, TBD |
| Threat model and access design | NW-REQ-003, NW-OPEN-003 | Security role, TBD |
| NSG flow log inventory and migration | NW-REQ-006, NW-OPEN-004 | Network role, TBD |
| Alert thresholds and rehearsal of the candidate runbook | NW-REQ-004, NW-OPEN-005 | Operations role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Network, workload and security teams request flow logging, connection monitoring and diagnostics. Self-service rights TBD. | Network owner and consumers. Agreement unverified. |
| Variants and prerequisites | Consumers supply networks, regions, paths to monitor, retention needs and incident contacts. | Consumer owners. Inputs unverified. |
| Service expectations | Alert response, support hours, log availability and retention TBD. No commitment. | Platform owner. Agreement unverified. |
| Ownership and boundaries | The platform team maintains instances, flow logs, monitors, storage and access. Network owners act on findings. Consumers own their endpoints. | Split unverified. |

## Requirements and traceability

These design requirements need approval from the adopting organisation.
The [Network Watcher standard](../../standards/network-watcher.md) covers the monitoring resources. The
[virtual network](../../standards/virtual-network.md) and
[Blob Storage](../../standards/blob-storage.md) standards apply to parts of this
design.

| Source ID | Source | Verification status |
| --- | --- | --- |
| NW-SRC-001 | Network Watcher overview, [OV] | Checked 2026-12-08 |
| NW-SRC-002 | Request to author a Network Watcher platform design | Not a versioned record. Business requirements unverified |
| NW-SRC-003 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Repository guardrails. Applicability assessed here |
| NW-SRC-004 | Other Microsoft Learn pages listed under sources | Checked 2026-12-08. Not tested in Azure |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| NW-REQ-001 | Offer diagnostics in every region in use (NW-SRC-001, 002) | Region list matches watcher inventory | NW-D1 | Inventory check missing |
| NW-REQ-002 | Keep traffic records for every virtual network (NW-SRC-002, VNET-STD-004) | Every virtual network has a flow log. Retention set. Unrecorded traffic listed. Retention value TBD | NW-D2, D5 | Coverage and retention tests missing |
| NW-REQ-003 | Protect diagnostic actions and traffic data (NW-SRC-003) | Allowed and denied access tested. Exceptions recorded | NW-D4, D5 | Access tests missing |
| NW-REQ-004 | Detect failure on agreed paths (NW-SRC-002) | Paths, thresholds and response times TBD | NW-D3 | Alert test missing |
| NW-REQ-005 | Control cost and stay within limits (NW-SRC-003, 004) | Log volume, budget and GR-003 values TBD | NW-D2, D3 | Cost and limit checks missing |
| NW-REQ-006 | Change and retire safely (NW-SRC-001, 004) | NSG flow logs migrated before retirement | NW-D1, D6 | Migration inventory missing |

## Diagrams

These views show the proposed design for Azure virtual machines and scale
sets. Version 0.2, updated 2026-12-12. Owner to be confirmed. Solid arrows
show the selected design and dashed arrows show optional paths. See the [decisions](#variants-and-key-decisions) and
[ADR catalogue](../../standards/decisions/README.md).

### Context and logical view

This view shows which traffic records reach storage and which signals can
trigger an alert.
[Source](../../diagrams/network-watcher-platform-logical.mmd).

```mermaid
flowchart TB
  subgraph sources["Monitored resources"]
    network["Virtual network"]
    host["Azure VM or scale set"]
    destination["Test destination"]
  end
  subgraph evidence["Restricted traffic data"]
    storage["Flow log storage"]
    capture["Separate capture storage"]
    workspace["Log Analytics workspace"]
  end
  alerts["Azure Monitor alerts"]
  host -->|"Connection Monitor test"| destination
  network -->|"Flow records"| storage
  storage -.->|"Traffic analytics"| workspace
  host -.->|"Packet capture with Shared Key exception"| capture
  host -->|"Connection Monitor results"| workspace
  host -->|"Connection Monitor metrics"| alerts
  workspace -->|"Log search rules"| alerts
```

Connection Monitor tests the path from the host. Its metrics can trigger
alerts independently of flow logs. Traffic analytics processes stored flow
records for log searches. Keep packet captures on the host unless a
time-limited Shared Key exception allows separate capture storage.

### Deployment view

This example places the watcher, hosts and flow log storage in one region
and subscription. [Source](../../diagrams/network-watcher-platform-deployment.mmd).

```mermaid
flowchart TB
  subgraph region["One subscription and region"]
    watcher["Network Watcher"]
    flow["Virtual network flow log"]
    monitor["Connection Monitor"]
    vnet["Virtual network"]
    host["Azure VM or scale set"]
    storage["Flow log storage"]
    watcher -->|"Child resource"| flow
    watcher -->|"Child resource"| monitor
    flow -->|"Targets"| vnet
    monitor -->|"Tests from"| host
    vnet -->|"Flow records"| storage
  end
  workspace["Log Analytics workspace"]
  storage -.->|"Traffic analytics"| workspace
  monitor -->|"Test results"| workspace
```

Use one Network Watcher per subscription and region with virtual networks.
Flow log storage can be in another subscription within the same tenant
and region [FAQ]. The traffic analytics
workspace can be in another supported region [TA]. A connection monitor
workspace for Azure Arc endpoints must be in the endpoint's region [FAQ].

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| NW-D1 | NW-REQ-001, 006 | Manage regional instances as part of the landing zone rather than relying only on automatic enablement. Adds configuration to own, and deleting the resource has large effects. | Recommended. [EN] | TBD |
| NW-D2 | NW-REQ-002, 005 | Turn on virtual network flow logs for every virtual network (VNET-STD-004). Choose traffic analytics per network. Storage, analytics and retention add cost. | Recommended. [VFL] | TBD |
| NW-D3 | NW-REQ-004–005 | Use connection monitor for agreed critical paths and diagnostic tools for incidents. Continuous tests need agents, owners and alert routing. | Recommended. [CM] | TBD |
| NW-D4 | NW-REQ-003 | Restrict who can run packet capture and read captures and flow logs. Give capture its own time-bound role. Tighter access may slow troubleshooting. | Recommended. [RB] | TBD |
| NW-D5 | NW-REQ-002–003 | Use dedicated flow log storage per region with public network access off. Keep captures on local disk by default. Use a separate capture account only with a shared key exception. More to operate. See [storage](#flow-log-and-capture-storage). | Recommended. [PC], [VFL] | TBD |
| NW-D6 | NW-REQ-006 | Migrate NSG flow logs to virtual network flow logs. Disable the old log first to avoid duplicate records, accepting a possible gap. Check the migration script's limits first, because accepted changes cannot be reverted. | Recommended. [MIG], [VFL] | TBD |

No ADR records a Network Watcher decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Automatic enablement only for the instance | NW-REQ-001, NW-D1 | The instance is not managed as code. Flow logs are still required on every virtual network | No charge to enable [OV]. The instance is not declared or reviewed. |
| Flow logs without traffic analytics | NW-REQ-002, 005, NW-D2 | Records kept for later investigation | Lower cost. Analysis is manual or by another tool. No log search alert on missing records. |
| Subnet or NIC flow logs in addition to the virtual network log | NW-REQ-002, NW-D2 | Part of a network needs different settings, or outbound ExpressRoute flows must be recorded | Precedence is network interface (NIC), then subnet, then virtual network [VFLM]. Coverage is harder to reason about. Not a replacement for VNET-STD-004. |
| Opt out of automatic enablement | NW-REQ-001 | Not recommended | Permanent. Opting back in needs Azure support [EN]. |
| Diagnostics on demand, no connection monitor | NW-REQ-004, NW-D3 | No path needs continuous testing | Failures are found by users or other monitoring. |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Capabilities

Network Watcher offers monitoring (topology view and connection monitor),
diagnostic tools, and traffic tools (flow logs and traffic analytics) [OV].
Pick the diagnostic tool by symptom. The agent is the Network Watcher Agent
extension. Diagnostic and capture prices were not checked.

| Question or symptom | Tool | Agent needed | Permission or cost note |
| --- | --- | --- | --- |
| Is a security rule blocking this VM's traffic? | IP flow verify [OV] | Not listed as needing it [FAQ] | `ipFlowVerify/action` [RB] |
| Which rules apply to traffic at a VM, scale set or application gateway? | NSG diagnostics [OV] | Not listed as needing it [FAQ] | It can also add a security rule, which changes the network [OV]. Exact action unverified |
| What rules are in force on this NIC? | Effective security rules [OV] | Not listed as needing it [FAQ] | **Inference:** `securityGroupView/action` [RB] |
| Is traffic routed the wrong way? | Next hop [OV] | Not listed as needing it [FAQ] | `nextHop/action`, VM read and NIC read [RB] |
| Can this source reach this destination now? | Connection troubleshoot [OV] | Yes, for the connectivity test [FAQ] | `connectivityCheck/action` [RB] |
| What is on the wire? | Packet capture [OV] | Yes [FAQ] | VM write is listed [RB]. Captures are sensitive |
| Why is a VPN gateway or connection failing? | VPN troubleshoot [OV] | Not listed as needing it [FAQ] | Writes logs to a storage account [VPN]. One at a time per subscription [OV] |
| Does a critical path keep working? | Connection monitor [CM] | Yes, on sources [CM] | See [connection monitor](#connection-monitor) |

Actions in the table are under `Microsoft.Network/networkWatchers/`.
Connection troubleshoot and NSG diagnostics do not support private Application
Gateway deployments [FAQ].

### Regional instances and lifecycle

- Network Watcher is enabled automatically in a virtual network's region [EN]
  when a network is created or updated there, unless the subscription opted out
  [OV]. Automatic enablement has no charge [OV].
- There is one instance per region per subscription [OV].
- **Deleting an instance cannot be reverted.** It deletes all its running
  operations, historical data and alerts [EN]. This includes flow logs, connection monitors
  and packet captures in that region [EN].
- The source does not say what "historical data" covers. Deleting one flow log
  keeps its stored data [VFLM]. Whether storage blobs and workspace rows survive
  deleting the instance is unverified. Treat them as at risk.
- The default resource group is `NetworkWatcherRG`. The name and group can be
  customised with PowerShell, the Azure CLI (group only) or REST [FAQ].
- The resource and its child resources cannot be moved across regions [FAQ].
- Instance names differ by how they were created. The portal uses
  `NetworkWatcher_{region}` and the Azure CLI `{region}-watcher` [EN]. Check the
  actual name before importing or referencing one.
- **Inference:** an instance may already exist before a Terraform run, so plan
  to import it or reference it. A `terraform destroy` that owns the instance
  would delete everything under it.

**Recommended** protection:

1. Keep the instance in separate Terraform state with
   `lifecycle { prevent_destroy = true }`.
2. Put a `CanNotDelete` resource lock on the instance. Child resources inherit
   it [LOCK], so you cannot delete a flow log or connection monitor while it is
   in place.
3. To remove a child resource, get approval, lift the lock, delete the child and
   restore the lock.
4. Review any plan that removes the instance.

Do not lock the traffic analytics `NWTA` resources [FAQ].

### Limits

From [OV] unless shown. No SKU tiers were seen on the pages read.

| Item | Limit |
| --- | --- |
| Connection monitors per region per subscription | 100 |
| Per monitor | 20 test groups, 100 sources and destinations, 20 test configurations |
| Packet capture sessions per region per subscription | 10,000, in parallel [PC] |
| VPN troubleshoot operations per subscription | 1 at a time |
| Packet capture session duration | Default limit 18,000 seconds (5 hours) [PC] |
| Continuous capture (preview) | Up to 604,800 seconds (7 days), only for supported VM and scale set SKUs and regions [PC] |

### Virtual network flow logs

- Targets are a virtual network, subnet or network interface [VFLM].
- Register the `Microsoft.Insights` resource provider first [VFLM].
- Records are collected at one-minute intervals [VFL]. ICMP is not logged
  [FAQ].
- Storage must be in the same region as the network and the same tenant.
  Premium storage accounts are not supported [VFL]. LRS, ZRS, GRS and GZRS are
  supported [VFLM]. BLOB-STD-004 sets which redundancy to use.
- Retention policies need a Standard general-purpose v2 account. A value of 0
  leaves expiry to other storage rules or manual deletion [VFLM]. If both a
  subscription rule and a flow log rule apply, the shorter retention wins
  [FAQ]. Check both before promising a retention period.
  An account supports 100 retention rules, each
  with up to 10 blob prefixes [VFL].
- Deleting a flow log does not delete the stored data [VFLM].
- Do not edit or delete a flow log blob while ingestion is in progress [VFL],
  [VFLM].
- **Changing or rotating a customer-managed key on the storage account stops
  virtual network flow logs.** Disable and re-enable them [VFL]. Include this
  step in any key rotation procedure.
- Flow log version 5 is available only in West Central US, East Asia and
  Microsoft's canary (early rollout) regions [VFL]. Where it is in preview,
  validate the final schema and regional availability before production
  automation [VFL].

**Coverage gaps.** The unsupported list includes:

- Container Instances, Container Apps, Logic Apps, Functions and App Service
- DNS Private Resolver, SQL Managed Instance, NetApp Files and Power Platform
- MariaDB, and Azure Database for MySQL and PostgreSQL.

The source page clearly excludes only the single server option of MySQL and
PostgreSQL, so check flexible server separately. ExpressRoute FastPath traffic
is not recorded when flow logging is enabled on the ExpressRoute gateway subnet
[VFL].

Outbound flows from VMs to an ExpressRoute circuit are also not recorded when
flow logging is enabled on the ExpressRoute gateway subnet. Record them at the
VM's subnet or network interface instead [VFL]. Capturing traffic at private
endpoint network interfaces is not currently supported [VFL].

#### Choose evidence for the path

An empty log cannot distinguish a quiet network from a blind spot. Send a
known request with a timestamp. Match the source, destination and result
across the signals available for that path.

| Path or workload | Gap in virtual network flow logs | Evidence to collect instead |
| --- | --- | --- |
| Private endpoint | No capture on the endpoint network interface. Version 5 Private Link Service context applies at the provider backend only [VFL]. | Check client DNS, the connection from the source and destination service diagnostics. |
| ExpressRoute | Logging only at the gateway subnet misses FastPath and outbound VM flows [VFL]. | Capture at a supported source subnet or VM interface and compare with the receiving application's records. |
| Unsupported managed workload | A missing flow cannot establish that access was denied. | Match application dependency telemetry with service logs and any firewall actually on the route. |
| Application request over an established connection | Connection evidence alone cannot establish that a request succeeded. | Correlate a request ID with the application result and dependency logs. |

If the expected signal is absent, record the observation gap and leave the
result unresolved. Repeat with a known denied request before relying on the
monitoring design.

### Check that flow records arrive

The operations owner (recommended) checks arrival after setup, after any change
and on a set interval.

- **Storage:** open the `insights-logs-flowlogflowevent` container. Find the
  newest `PT1H.json` file for the flow log [VFLM]. Its timestamp should update,
  or a new file appear, within a few minutes [FAQ].
- **Traffic analytics:** run this query in the workspace [TAS]. Processing runs
  every 60 or 10 minutes [FAQ]. Aggregation and ingestion can take up to 1 hour
  [TAS]. The first dashboard report can take up to 30
  minutes [FAQ]. The query has not been tested.

```kusto
NTANetAnalytics
| where SubType =~ "FlowLog"
| summarize LastFlow = max(FlowEndTime), LastIngestion = max(TimeGenerated) by FlowLogResourceId
```

The [table reference](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/ntanetanalytics)
uses `Flowlog` and [TAS] uses `FlowLog`. Match either spelling.
Compare the latest observed flow with the latest ingestion. A delayed
record can arrive now for older traffic. These maxima may come from different
rows. A flow log with no rows does not appear in the result, so compare the result
with your flow log list. A network with no traffic can also look stale
(**Inference**).

With traffic analytics, **Recommended:** a log search alert on stale or missing
rows. Allow for the processing interval and up to 1 hour of ingestion [TAS].
Without traffic analytics, no supported missing-data alert is known
(NW-OPEN-006). Check the newest blob by hand or with your own automation.

### Traffic analytics

- Processing runs every 60 minutes by default, or every 10 minutes if chosen
  [FAQ].
- Its region support differs from flow log support. A workspace in another
  supported region can be used [TA].
- It creates data collection rule and endpoint resources prefixed `NWTA`.
  Changing them may break it [RB].
- It cannot ingest to a workspace behind a network security perimeter (a network
  boundary around platform services) [FAQ].
- Disable traffic analytics before, or in the same command as, disabling its
  flow log [VFLM].

### Connection monitor

- Sources can be Azure VMs, scale sets and Azure Arc-enabled on-premises hosts.
  Destinations need no extension [CM].
- The Log Analytics agent is no longer supported for monitoring on-premises
  machines [CM].
- For a virtual network, subnet or scale set, coverage levels from Low to Full
  set roughly what percentage of its instances are monitored [CM].
- Endpoint status is re-evaluated once every 24 hours [CM].
- Connection monitor (classic) is no longer available [CM].
- For Arc endpoints, the Log Analytics workspace must be in the same region as
  the endpoint [FAQ].

### Agent and network requirements

- For Azure VM sources, Connection Monitor, packet capture and the connection
  troubleshoot connectivity test need the Network Watcher Agent extension
  [FAQ]. For Arc sources use the [separate agent steps](#get-started).
- On Azure VMs and scale sets, the agent needs outbound TCP to `169.254.169.254` port 80 and
  `168.63.129.16` port 8037, and connectivity to storage to upload captures
  [AG].
- The extension is not supported on AKS clusters (stated on the Linux version
  of the page) [AG].
- Subnets in new virtual networks default to private for API versions released
  after 31 March 2026, and in the portal. Existing networks are not changed
  [DOA].
- VMs in a private subnet can still reach Azure Storage accounts in the same
  region without an explicit outbound method [DOA].
- Test an upload to the selected capture account. Same-region reachability
  alone does not prove storage permissions or firewall access. Other public
  or cross-region test destinations may need an explicit outbound path. See [NAT Gateway](../networking/nat-gateway-platform.md).

### Flow log and capture storage

The whole [Blob Storage standard](../../standards/blob-storage.md) applies to
both accounts. It has not been tested against flow log or capture writes. These
lines matter most:

| Standard | Flow log account | Capture account (only if used) |
| --- | --- | --- |
| BLOB-STD-001: public network access off, private endpoint | Private endpoint for writes [FAQ] and readers | Capture upload over a private endpoint is unverified |
| BLOB-STD-002: no Shared Key or anonymous access | Whether flow logs work with Shared Key off is unverified | Shared Key needed, so a time-limited exception is required [PC] |
| BLOB-STD-003: secure transfer, TLS 1.2 or later | Required | Required |
| BLOB-STD-007: blob service logs to a monitored destination | Required | Required |

Network behaviour from [FAQ]:

- Flow logs can write to storage with a private endpoint.
- Service endpoints need no extra configuration.
- A firewalled account must allow trusted Azure services. It can log 403 errors
  because the service tries a key and then a token.

**Recommended:** keep public network access off. Test that flow records still
arrive. If they need the trusted services setting, record a
[GR-001](../../standards/all-resources/GR-001-network-isolation.md) exception
under BLOB-STD-001. The security owner is the recommended approver. Your
organisation names the approver.

### Identity and access

Owner, Contributor, Network Contributor or a custom role can use Network
Watcher. A custom role needs the actions listed for each capability [RB].
Network Contributor does not include some Storage, Compute, Log Analytics, data
collection rule and endpoint actions [RB].

| Task | Main actions [RB] | Note |
| --- | --- | --- |
| Diagnose, read-only | IP flow verify, next hop and connection troubleshoot actions | No VM write. Keep NSG rule changes out |
| Capture packets | `Microsoft.Network/networkWatchers/packetCaptures/*` actions, plus `Microsoft.Compute/virtualMachines/Read` and `Write` (or the scale set equivalents). For the storage account option only, also `Microsoft.Storage/storageAccounts/Read`, `listServiceSas/Action`, `listAccountSas/Action` and `listKeys/Action` | Broad, see below. `listKeys` gives data access |
| Install the agent | `Microsoft.Compute/virtualMachines/extensions/Read` and `Write` (or the scale set equivalents) | Host owner |
| Configure flow logs | `Microsoft.Network/networkWatchers/flowLogs/*` actions, `configureFlowLog/action`, `queryFlowLogStatus/action`, storage key or shared access signature actions | See the key warning below |
| Add traffic analytics | Network and compute reads, workspace read and `sharedkeys/action`, data collection rule and endpoint actions | The rule and endpoint actions are needed on the workspace subscription |
| Manage connection monitors | `Microsoft.Network/networkWatchers/connectionMonitors/*` actions | |
| Read stored data | Not covered by [RB]. Needs read access to the storage data and the workspace | Role choice not checked |

The `*` is shorthand here. [RB] lists each action. Use those lists to write the
role.

**Warnings:**

- `virtualMachines/Write` lets the holder change VMs, not only capture on them.
- **Inference:** a holder of `listKeys` can read data in that storage account.
  Flow log configuration is therefore not separate from data access. Nor is
  packet capture to a storage account.
- `Microsoft.Network/networkWatchers/delete` can destroy everything under an
  instance. Grant it to very few.

**Recommended:** separate read-only diagnostics, packet capture and flow-log configuration permissions.
Time-limit capture access. Scope watcher packet-capture actions to the relevant Network Watcher resource.
Grant required compute actions at the target VM or scale-set scope, with storage grants only where capture storage requires them.
A VM-scoped assignment alone cannot authorise actions on the separate watcher resource [RB].
Keep capture control separate from stored-data reader access. Test an approved capture and denial against an unrelated watcher, VM and destination.
These scope checks remain unperformed. Give stored-data read access separately.

### Packet capture handling

**Captures can hold application payloads and credentials.** All bytes of each
packet are captured if the byte limit is left blank [PC].

Packet capture uses a shared access signature to write to storage, so the
account needs key access. Without it, captures can only be saved to the VM's
local disk [PC]. Choose one:

1. **Default (Recommended): local disk.** It needs no Shared Key exception.
   Collect the files by a route your organisation approves, then delete them
   from the VM. The route is not defined here.
2. **Storage account.** First get a time-limited BLOB-STD-002 exception from the
   accountable approver. Record it under the fallback rules of
   [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md). Use an
   account that holds only captures.

**Recommended** controls for every capture:

- approval before it starts
- a filter on protocol, addresses and ports [PC]
- a limit on bytes per packet and session time (34 bytes captures only the IPv4
  header) [PC]
- a retention period and deletion step for files in storage and on local disk
- an alert on packet capture and flow log changes. Activity log coverage for
  these operations is unverified.

### Data, zones and regions

- The service is zone-resilient by default, with no configuration [FAQ].
- It is regional [EN]. No cross-region failover statement was found.
- It does not store customer data except for connection monitor, which is
  stored in a single region [FAQ].
- Flow log storage resilience follows the account's redundancy setting.

### Monitoring and alerts

- Connection monitor provides `ChecksFailedPercent`, `RoundTripTimeMs` and
  `TestResult` metrics for metric alerts with action groups [CM].
- Its data is stored in Log Analytics [CM].
- Azure Monitor's general platform-metric retention is 93 days, with a maximum
  30-day query window per Metrics chart [AMM]. The Connection Monitor page
  still states 30 days [CM]. Treat the longer period as an inference for this
  resource until confirmed by querying older data. Set Log Analytics retention
  independently for the required operational and audit history. Query the oldest required date and check the storage cost.
- Traffic analytics has no built-in alerting. Use log search alerts [FAQ].
- For missing flow records, see
  [check that flow records arrive](#check-that-flow-records-arrive).
- Resource logs and activity log coverage for Network Watcher itself are
  unverified.

### Cost

- Flow logs are charged per GB collected, with 5 GB free per month per
  subscription. Traffic analytics is charged per GB processed with no free
  tier. Storage is charged separately [VFL].
- Gateway traffic is included in flow logs and can raise volume [VFL].
- **Microsoft recommends** disabling NSG flow logs before enabling virtual
  network flow logs, to avoid duplicate records and extra cost [VFL].
- Traffic analytics writes "enhanced logs" (its processed records) to the
  workspace. Their retention is free for the first 31 days, or 90 days with
  Microsoft Sentinel [FAQ].
- The same page notes extra storage transactions, with a cost impact, from
  traffic analytics, stated for NSG flow logs [FAQ].
- Connection monitor, diagnostic and packet capture prices were not checked.

### Retirements and changes

- NSG flow logs retire on 30 September 2027. New ones can no longer be created.
  Existing flow log resources are deleted after that date. Stored records
  remain [OV], [MIG].
- After the retirement date, traffic analytics enabled for NSG flow logs is no
  longer supported [MIG].
- The migration script does not support environments with PaaS solutions where
  NSG flow logs are in your subscription but the target resources are in other
  subscriptions. Enable virtual network flow logs on those by hand [MIG].
- **Once you accept the script's changes, you cannot revert them** [MIG].
- Agent version `1.4.4064.1` was the latest listed. Automatic upgrade can take
  up to 30 days. The supported operating system list still includes
  distributions past end of life, so it is not a support statement from the
  distribution owner [AG].

**Recommended** migration order (NW-D6):

1. List NSG flow logs now. In the portal, open **Network Watcher**, then **Migrate
   flow logs**, to see counts per subscription and region [MIG]. Or list per
   region:

   ```azurecli
   az network watcher flow-log list --location <region> --out table
   ```

2. Record consumers, queries and retention rules that depend on them. Queries on
   `AzureNetworkAnalytics_CL` must move to `NTANetAnalytics` [TAS].
3. Choose the method. [MIG] says when to use its script and when Azure Policy.
   For the script, download it and its JSON file from the portal [MIG].
4. Freeze topology changes in the affected subscriptions and regions before you
   run the script [MIG].
5. Run the script's analysis and review the report. Check what will be disabled
   and created [MIG].
6. Choose migration with or without aggregation. Check the result before you
   accept it, because acceptance is final [MIG]. For unsupported cases, disable
   the NSG flow log, then create the virtual network flow log.
7. Confirm the old logs show disabled and the new logs exist [MIG].
8. Confirm records and analytics arrive, as in
   [check that flow records arrive](#check-that-flow-records-arrive). Move the
   queries and retention rules.
9. Get approval and lift the instance's resource lock. Delete the migrated NSG
   flow logs [MIG], then restore the lock.

### Source conflicts and unchecked items

| Topic | Conflict or gap | Treatment here |
| --- | --- | --- |
| On-premises connection monitor | The page still tells users to enable the legacy Network Performance Monitor solution and mentions Log Analytics agents, while saying that agent is unsupported | Conflicting. Do not follow the legacy steps. Use Arc-enabled hosts and verify |
| Extension on Arc sources | [CM] lists Arc-enabled on-premises hosts among sources enabled with the Network Watcher extension. Its on-premises steps name the Azure Arc agent and Azure Monitor Agent instead | Conflicting. [Get started](#get-started) follows the on-premises steps. Verify |
| Metric retention | [CM] says Azure Monitor stores metrics for only 30 days by default. [AMM] says platform metrics are stored for 93 days, with 30 days per chart | Use [AMM]. **Inference:** connection monitor metrics are platform metrics |
| MySQL and PostgreSQL flow logging | Unsupported entries link to single server only | Verify flexible server for the intended design |
| Not checked | SLA, other prices, regional availability, resource logs, a reliability guide beyond the FAQ, Azure security baseline | Verify before use |

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Network Watcher instance | Regional diagnostics. NW-REQ-001 | Azure management plane | Network owner. No component |
| Flow logs and traffic analytics | Traffic evidence. NW-REQ-002 | Storage, Log Analytics | Network owner. Candidate [Network Watcher example](../../../infra/terraform/examples/network-watcher/README.md) and [VNet example](../../../infra/terraform/examples/virtual-network/README.md) |
| Connection monitor and agent | Path testing. NW-REQ-004 | VM or Arc extension, alerts | Network and host owners. Unverified |
| Storage and workspace | Traffic data. NW-REQ-002–003, 005 | Access, retention, encryption | Data and security owners. Unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscriptions, regions, resource groups, state | Enterprise supplies scope. Platform manages instances | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) builds networks and peerings. It does not configure flow logs |
| Identity | Diagnostic and data reader roles | Identity team assigns. Platform reviews | Untested |
| Networking | Agent outbound paths, storage access, DNS | Network owner supplies. Host owners install the agent | Untested |
| Governance | Flow log policy, tags, exceptions | Governance and security owners decide | No assignment |
| Monitoring | Workspace, alerts, incident routing | Operations supplies. Consumers supply contacts | [Central monitoring](../../patterns/management/central-monitoring.md) maps no Network Watcher alerts |

## Security and threat model

Assets are flow records, packet captures, connection monitor data, network
configuration and the identities that can run diagnostics. Trust boundaries are
operator to management plane, host to storage, and storage and workspace to
their readers. No formal threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| NW-T1: traffic data read by the wrong people or kept longer than allowed | NW-REQ-002–003. GR-002 covers encryption and authentication only. Apply the current data and logging guardrails below to agreed retention | Scoped roles and retention rules. Security and data owners | Allowed, denied and retention tests missing | Acceptance TBD |
| NW-T2: network failure goes unnoticed | NW-REQ-004 | Monitors and alerts. Operations owner | Break a test path and confirm the alert. Missing | Untested paths remain blind. Acceptance TBD |
| NW-T3: instance deleted, removing logs, monitors and history | NW-REQ-001, 006 | Restricted delete rights, resource lock, separate state. Platform owner | Denied delete test missing | Privileged error remains. Acceptance TBD |
| NW-T4: flow logs stop after a key rotation | NW-REQ-002 | Re-enable step and [arrival check](#check-that-flow-records-arrive). Storage and operations owners | Rotation rehearsal missing | Records lost while stopped. No alert known without traffic analytics. Acceptance TBD |
| NW-T5: shared key access for captures exposes storage | NW-REQ-003, GR-002 | Local capture by default. Otherwise separate account, key rotation, approved exception. Security owner | Exception record missing | Key holder can read captures. Acceptance TBD |
| NW-T6: traffic assumed recorded is not | NW-REQ-002 | Record coverage gaps and other evidence sources. Log VM subnets or interfaces for outbound ExpressRoute flows. Network owner | Coverage review missing | ICMP, private endpoint interfaces and unsupported services stay unrecorded. Acceptance TBD |
| NW-T7: capture files expose payloads or credentials | NW-REQ-003 | [Capture handling](#packet-capture-handling) controls. Security and host owners | Approval and deletion tests missing | Data readable until deleted. Acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Virtual network](../../patterns/networking/virtual-network.md) | [Flow logs](#virtual-network-flow-logs) | NW-REQ-002 | Its example can add a flow log, off by default. Turn it on to meet VNET-STD-004 |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#monitoring-and-alerts) | NW-REQ-004 | Network Watcher alerts not mapped |
| [Flow-log pattern](../../patterns/management/networkwatcher-standard.md), guidance | Instances, storage, monitors, access | NW-REQ-001, 003, 005–006 | One VNet flow-log module exists. Capture, connection monitoring and traffic analytics remain separate |

## Well-Architected Framework and evidence

Microsoft publishes no Azure Well-Architected service guide for Network Watcher
([service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/),
checked 2026-12-08). The grouping below is this repository's synthesis of
product documentation, not a Microsoft assessment or certification.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | NW-REQ-004, NW-D3 | Monitor agreed paths. Protect the instance | No cross-region failover statement. Targets missing |
| Security | NW-REQ-003, NW-D4–D5 | Scoped roles, protected storage, recorded exceptions | Shared key need for storage captures. No threat model |
| Cost Optimization | NW-REQ-005, NW-D2 | Choose analytics and retention. Avoid duplicates | Volumes and prices partly unchecked |
| Operational Excellence | NW-REQ-006, NW-D1, D6 | Declared instances, migration, runbooks | VNet flow-log component and procedure exist. Other diagnostic capabilities and live proof remain open |
| Performance Efficiency | NW-REQ-005, NW-D3 | Plan monitors and captures within limits | Demand not measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Follow [get started](#get-started) | Supply paths, retention and contacts. Install agent | [Procedure](../../runbooks/network-watcher-operations.md) exists. Rehearsal remains open |
| Operations | Watch alerts, [check records arrive](#check-that-flow-records-arrive), manage cost and agent versions | Report failures. Act on findings | Thresholds TBD |
| Change and transition | Plan key rotation, NSG migration and analytics changes | Test queries and dashboards that use the logs | No migration plan |
| Exceptions and deprecation | Review shared key, trusted services and unrecorded traffic | Accept risk through the accountable authority | None approved |
| Offboarding | Follow the steps below | Confirm records are no longer needed | [Procedure](../../runbooks/network-watcher-operations.md) exists. Rehearsal remains open |

Offboard in this order:

1. Confirm the records are no longer needed. Remove a flow log only when its
   virtual network is being retired (VNET-STD-004).
2. Get approval and lift the instance's resource lock.
3. Disable traffic analytics before, or in the same command as, disabling its
   flow log [VFLM].
4. Delete the flow logs and connection monitors. Restore the lock.
5. Apply authorised retention to stored data and capture files. Deleting a flow
   log leaves its data [VFLM].

## Deployment and guardrails

The [module](../../../infra/terraform/modules/management/network-watcher/README.md), [example](../../../infra/terraform/examples/network-watcher/README.md) and [procedure](../../runbooks/network-watcher-operations.md) cover one VNet flow log through an existing watcher.
Apply the [standard](../../standards/network-watcher.md) to NW-REQ-001–006, with exclusions for capabilities outside this profile.
Use an empty dedicated storage account without lifecycle rules, because creation can overwrite them.
Mock assertions do not establish record arrival, effective retention or safe storage configuration. The
[virtual network example](../../../infra/terraform/examples/virtual-network/README.md)
can add a flow log to an existing Network Watcher and storage account, with
optional traffic analytics. Its [mock tests](../../../infra/terraform/examples/virtual-network/tests/baseline.tftest.hcl)
check the default omission and the configured target and retention.
The [Azure test](../../../infra/tests/azure/virtual-network/evidence-2026-12-11.md)
supplied no flow log. To meet VNET-STD-004, supply `flow_log` or confirm
another deployment manages it. Verify the target network, effective
retention and [arrival of records](#check-that-flow-records-arrive).

Azure Verified Modules lists a Terraform resource module,
`avm-res-network-networkwatcher`, at version 0.4.0 in its
[index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/)
(Microsoft-maintained, outside Microsoft Learn, checked 2026-12-08). Its
contents were not inspected.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| NW-REQ-003, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | None for flow log or capture storage | Private access and flow record. Network and policy owners |
| NW-REQ-003, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | None for this design | Encryption, authentication and shared key exception. Security and policy owners |
| NW-REQ-005, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | None for Network Watcher resources | Tag values and controls. Governance owner |

This repository implements or assigns none of the built-in policies below.

[POL] describes two built-in policies for virtual network flow logs:

- "Audit flow logs configuration for every virtual network"
- "Deploy a flow log resource with target virtual network"
  (`DeployIfNotExists` or `Disabled`, retention default 30 days, needs
  Contributor or Owner).

Review the deploying identity's rights and the retention default before
assigning the second.

The networking policy reference lists more built-ins [PREF], including:

- "Network Watcher should be enabled" (`AuditIfNotExists` or `Disabled`),
  relevant to NW-D1
- "Network Watcher flow logs should have traffic analytics enabled" (`Audit` or
  `Disabled`), relevant to NW-D2 where you choose analytics.

## Current guardrail applicability

NW-REQ-002 and NW-D2 inherit NW-STD-002–003 for flow logging and coverage limitations. NW-REQ-003 and NW-D4/D5 inherit NW-STD-004–006 for data readers, capture authority and encryption. The flow-log module covers selected settings. The procedure supplies manual outcome checks.

GR-004–012 apply to the service scope below, including its external dependencies.
Trace NW-REQ-001–006 through the [network-watcher standard](../../standards/network-watcher.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Verify diagnostic callers and stored-data reader identities. NW-REQ-001–006. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Separate watcher, compute and storage grants at their own scopes. NW-REQ-001–006. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Protect capture payloads and any approved storage-key fallback. NW-REQ-001–006. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Prove flow-record arrival, diagnostic audit and alert routing. NW-REQ-001–006. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Preserve retained records separately and rebuild diagnostic configuration. NW-REQ-001–006. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Review supported capture agents, workloads and diagnostic features. NW-REQ-001–006. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve capture, storage and analytics locations and retention. NW-REQ-001–006. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review monitored targets, lifecycle-rule impact and retention changes. NW-REQ-001–006. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Detect stale records, changed targets and drift in storage or grants. NW-REQ-001–006. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner. Open |
| Architecture approval | Logging scope, access model, threat model and responsibilities | Architecture, security and operations. Open |
| Deployable | Component, controls, tests and runbook at a recorded revision | Engineering, security and operations. Open |
| Environment verification | Authorised flow log, alert, access and capture tests | Environment owners. No deployment performed |

## Validation checklist

- [ ] Confirm regions, logging scope, retention, targets and owners.
- [ ] Recheck sources, coverage gaps and region support.
- [ ] Confirm every virtual network has a flow log.
- [ ] Confirm a recent `PT1H.json` blob for each flow log, within a few minutes
      of traffic.
- [ ] Where traffic analytics is on, confirm recent `NTANetAnalytics` rows after
      the processing interval. Ingestion can take up to 1 hour [TAS].
- [ ] Test allowed and denied access to diagnostics and stored data.
- [ ] Confirm capture files are deleted after their retention period.
- [ ] Break a monitored path and confirm the alert.
- [ ] Rehearse key rotation and NSG flow log migration.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| NW-OPEN-001 | NW-REQ-002–003, NW-D2, D4 | Access, retention, targets and acceptance of the [Network Watcher standard](../../standards/network-watcher.md) not agreed | Network, security and architecture owners | Open |
| NW-OPEN-002 | NW-D1, D5 | VNet flow-log component exists. Dedicated diagnostic policies and live proof remain open | Engineering owner | Open |
| NW-OPEN-003 | NW-T1–T7, NW-D5 | No threat model, risk acceptance or storage exception decision. Private-only storage writes untested | Security owner | Open |
| NW-OPEN-004 | NW-REQ-006, NW-D6 | NSG flow log inventory and migration due before 30 September 2027 | Network owner | Open |
| NW-OPEN-005 | NW-REQ-004 | Flow-log procedure exists. Agreed paths, thresholds and live rehearsal remain open | Operations owner | Open |
| NW-OPEN-006 | NW-REQ-002, NW-T4 | No supported missing-data alert known for flow logs without traffic analytics | Operations owner | Open |

## Related artefacts and sources

- Reference architectures: [Azure Monitor](azure-monitor-platform.md),
  [NAT Gateway](../networking/nat-gateway-platform.md),
  [network security and inspection](../networking/network-security-inspection-platform.md).
- Patterns: [virtual network](../../patterns/networking/virtual-network.md),
  [central monitoring](../../patterns/management/central-monitoring.md).
- Standards: [virtual network](../../standards/virtual-network.md),
  [Blob Storage](../../standards/blob-storage.md).
- Guardrails: GR-001, GR-002 and GR-003 above.
- Service guide and selection guide: none identified in this repository.

Microsoft Learn sources, checked 2026-12-08:

- OV: [Network Watcher overview](https://learn.microsoft.com/en-us/azure/network-watcher/network-watcher-overview)
- EN: [Enable or disable Network Watcher](https://learn.microsoft.com/en-us/azure/network-watcher/network-watcher-create)
- FAQ: [Frequently asked questions](https://learn.microsoft.com/en-us/azure/network-watcher/frequently-asked-questions)
- VFL: [Virtual network flow logs](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview)
- VFLM: [Manage virtual network flow logs](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-manage)
- POL: [Flow log policies](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-policy)
- TA: [Traffic analytics](https://learn.microsoft.com/en-us/azure/network-watcher/traffic-analytics)
- TAS: [Traffic analytics schema](https://learn.microsoft.com/en-us/azure/network-watcher/traffic-analytics-schema)
- CM: [Connection monitor](https://learn.microsoft.com/en-us/azure/network-watcher/connection-monitor-overview)
- PC: [Packet capture](https://learn.microsoft.com/en-us/azure/network-watcher/packet-capture-overview)
- VPN: [Diagnose on-premises VPN connectivity](https://learn.microsoft.com/en-us/azure/network-watcher/network-watcher-diagnose-on-premises-connectivity)
- AG: [Manage the Network Watcher Agent](https://learn.microsoft.com/en-us/azure/network-watcher/network-watcher-agent-manage)
- RB: [Permissions](https://learn.microsoft.com/en-us/azure/network-watcher/rbac-permissions)
- MIG: [Migrate NSG flow logs](https://learn.microsoft.com/en-us/azure/network-watcher/nsg-flow-logs-migrate)
- DOA: [Default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)
- LOCK: [Lock Azure resources](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources)
- AMM: [Azure Monitor Metrics](https://learn.microsoft.com/en-us/azure/azure-monitor/metrics/data-platform-metrics)
- PREF: [Networking policy reference](https://learn.microsoft.com/en-us/azure/networking/policy-reference)
