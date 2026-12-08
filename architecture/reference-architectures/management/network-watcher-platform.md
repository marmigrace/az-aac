---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Network Watcher platform reference architecture

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance; draft, not deployed |
| Version | 0.2; replaces outline 0.1 |
| Domain | Management; networking, security, data and governance dependencies |
| Owner | Network platform owner recommended; appointment unverified |
| Last reviewed | 2026-12-08; sources checked on that date during research for this document; no design review |

Statements marked **Microsoft recommends** are Microsoft advice. Statements
marked **Recommended** are this repository's design choices. Statements marked
**Inference** are reasoned from sources that do not say it directly. Other cited
statements describe documented product behaviour, which has not been tested in
Azure. Keys such as [OV] are listed under
[sources](#related-artefacts-and-sources).

## Problem

Teams that run virtual networks need to find out why a connection fails, watch
important network paths and keep a record of traffic. Without a shared design,
flow logging is patchy, diagnostic access is too wide, traffic records pile up
with no owner, and a retiring log type goes unmigrated.

## Drivers

| Driver | Source | Status |
| --- | --- | --- |
| Reusable network monitoring and diagnostics | NW-SRC-002 | Authoring request; not an approved requirements record |
| NSG flow logs retire on 30 September 2027 | [OV], [MIG] | Product retirement |
| Documented and controlled network paths | NW-SRC-003, GR-001 | Repository guardrail |
| Protected and authenticated access to traffic data | NW-SRC-003, GR-002 | Repository guardrail |
| Cost metadata | NW-SRC-003, GR-003 | Repository guardrail |

## Benefits

Expected, not measured:

- operators can test and explain connectivity without building their own tools;
- agreed networks have traffic records with a known retention;
- failures on agreed paths raise alerts.

## Scope

### Applicability

Network Watcher is for monitoring, diagnosing, viewing metrics and enabling or
disabling logs for Azure infrastructure as a service (IaaS). It is not designed
for platform as a service (PaaS) monitoring or web analytics [OV]. Use the
[Azure Monitor platform](azure-monitor-platform.md) for wider telemetry.

Regions, subscriptions, logging scope, retention, targets and owners are
adopter inputs.

### Inclusions

Regional Network Watcher instances, virtual network flow logs, traffic
analytics, connection monitor, the diagnostic tools, their storage and access,
and the operating boundaries.

### Exclusions

Network design (see the
[virtual network pattern](../../patterns/networking/virtual-network.md)),
traffic inspection (see
[network security and inspection](../networking/network-security-inspection-platform.md)),
workload and application monitoring, security analytics over flow records and
the Log Analytics workspace design.

### Backlog

Not designed. Priority and dates are TBD; none is a commitment.

| Backlog item | Related IDs | Owner |
| --- | --- | --- |
| Terraform component for watcher, flow log storage and connection monitor | NW-OPEN-002 | Engineering role, TBD |
| Requirements register entry | NW-OPEN-001 | Architecture role, TBD |
| Threat model and access design | NW-REQ-003, NW-OPEN-003 | Security role, TBD |
| NSG flow log inventory and migration | NW-REQ-006, NW-OPEN-004 | Network role, TBD |
| Troubleshooting runbook and alerts | NW-REQ-004, NW-OPEN-005 | Operations role, TBD |

### Platform service contract

| Contract element | Recommended scope, expectation or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Network, workload and security teams request flow logging, connection monitoring and diagnostics. Self-service rights TBD. | Network owner and consumers; agreement unverified. |
| Variants and prerequisites | Consumers supply networks, regions, paths to monitor, retention needs and incident contacts. | Consumer owners; inputs unverified. |
| Service expectations | Alert response, support hours, log availability and retention TBD; no commitment. | Platform owner; agreement unverified. |
| Ownership and boundaries | Platform maintains instances, flow logs, monitors, storage and access; network owners act on findings; consumers own their endpoints. | Split unverified. |

## Requirements and traceability

These are design-scoped requirements, not approved enterprise obligations. No
requirement register exists for Network Watcher; the table moves to
`architecture/requirements/` when one is created.

| Source ID | Source | Verification status |
| --- | --- | --- |
| NW-SRC-001 | Network Watcher overview, [OV] | Checked 2026-12-08 |
| NW-SRC-002 | Request to author a Network Watcher platform design | Not a versioned record; business requirements unverified |
| NW-SRC-003 | [GR-001](../../guardrails/GR-001-network-isolation.md), [GR-002](../../guardrails/GR-002-encryption-and-tls.md), [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Repository guardrails; applicability assessed here |
| NW-SRC-004 | Other Microsoft Learn pages listed under sources | Checked 2026-12-08; not tested in Azure |

| Requirement ID | Platform requirement and source | Target or acceptance criteria | Design and decision | Validation and evidence |
| --- | --- | --- | --- | --- |
| NW-REQ-001 | Offer diagnostics in every region in use (NW-SRC-001, 002) | Region list matches watcher inventory | NW-D1 | Inventory check missing |
| NW-REQ-002 | Keep traffic records where needed (NW-SRC-002) | Scope, exclusions and retention TBD | NW-D2, D5 | Coverage and retention tests missing |
| NW-REQ-003 | Protect diagnostic actions and traffic data (NW-SRC-003) | Allowed and denied access tested; exceptions recorded | NW-D4, D5 | Access tests missing |
| NW-REQ-004 | Detect failure on agreed paths (NW-SRC-002) | Paths, thresholds and response times TBD | NW-D3 | Alert test missing |
| NW-REQ-005 | Control cost and stay within limits (NW-SRC-003, 004) | Log volume, budget and GR-003 values TBD | NW-D2, D3 | Cost and limit checks missing |
| NW-REQ-006 | Change and retire safely (NW-SRC-001, 004) | NSG flow logs migrated before retirement | NW-D1, D6 | Migration inventory missing |

## Diagrams

Both views are recommendations, not evidence of deployment. Version 0.2,
2026-12-08; owner TBD. Not rendered or visually reviewed; generic shapes.
Legend: "Recommended" is proposed here, "External" is owned elsewhere; a solid
arrow is configuration or data flow and a dotted arrow is a signal or
reference. Related: [decisions](#variants-and-key-decisions) and
[ADR catalogue](../../adrs/README.md).

### Context and logical view

**Network Watcher platform, context and logical view.** Status: recommended,
not deployed.
[Source](../../diagrams/network-watcher-platform-logical.mmd).

```mermaid
flowchart LR
  operator["External: operator or pipeline"]
  subgraph sources["Trust boundary: monitored networks and hosts (external)"]
    vnet["External: virtual network, subnet or NIC"]
    host["External: VM, scale set or Arc-enabled host with agent"]
  end
  watcher["Recommended: regional Network Watcher"]
  subgraph evidence["Trust boundary: traffic data"]
    storage["Recommended: flow log and capture storage"]
    workspace["External: Log Analytics workspace"]
  end
  alerts["External: alerts and incident response"]
  endpoints["External: monitored destinations"]

  operator -->|"configure and run diagnostics"| watcher
  watcher -->|"diagnose and record"| vnet
  watcher -->|"connection tests and captures"| host
  host -->|"test traffic"| endpoints
  vnet -->|"flow records"| storage
  host -->|"capture files"| storage
  storage -->|"traffic analytics"| workspace
  watcher -->|"connection monitor results"| workspace
  watcher -.->|"metrics"| alerts
  workspace -.->|"log search alerts"| alerts
```

Text description: operators configure the regional Network Watcher and run
diagnostics against networks and hosts. Flow records and packet captures are
written to storage. Traffic analytics and connection monitor results go to a
Log Analytics workspace. Metrics and log searches feed alerts. Storage and
workspace readers can see traffic data, so they form a trust boundary.

### Deployment view

**Network Watcher platform, deployment view.** Status: recommended, not
deployed. [Source](../../diagrams/network-watcher-platform-deployment.mmd).

```mermaid
flowchart TB
  deploy["Recommended: reviewed pipeline and protected state"]
  subgraph tenant["Microsoft Entra tenant (external)"]
    subgraph sub["Subscription (adopter input), repeated per subscription and region"]
      subgraph region["Azure region of the virtual network"]
        watcher["Recommended: Network Watcher, one per region per subscription"]
        flow["Recommended: flow log and connection monitor child resources"]
        vnet["External: virtual network"]
        storage["Recommended: storage account, same region and tenant"]
      end
    end
  end
  workspace["External: Log Analytics workspace, region may differ"]

  deploy -->|"deploys and configures"| watcher
  watcher -->|"contains"| flow
  flow -.->|"targets"| vnet
  vnet -->|"flow records"| storage
  storage -->|"traffic analytics processing"| workspace
```

Text description: each subscription has one Network Watcher in each region that
has virtual networks. Flow logs and connection monitors are its child
resources. Flow log storage is in the same region and tenant as the network.
The traffic analytics workspace can be in another supported region [TA]. A
connection monitor workspace for Arc endpoints must be in the endpoint's region
[FAQ].

## Variants and key decisions

| Decision ID | Requirement IDs | Choice, rationale and trade-off | Status and evidence | Owner |
| --- | --- | --- | --- | --- |
| NW-D1 | NW-REQ-001, 006 | Manage regional instances as part of the landing zone rather than relying only on automatic enablement. Adds configuration to own, and deleting the resource has large effects. | Recommended; [EN] | TBD |
| NW-D2 | NW-REQ-002, 005 | Use virtual network flow logs where traffic evidence is needed. Storage, analytics and retention add cost. | Recommended; [VFL] | TBD |
| NW-D3 | NW-REQ-004–005 | Use connection monitor for agreed critical paths and diagnostic tools for incidents. Continuous tests need agents, owners and alert routing. | Recommended; [CM] | TBD |
| NW-D4 | NW-REQ-003 | Restrict who can run packet capture and read captures and flow logs. Tighter access may slow troubleshooting. | Recommended; [RB] | TBD |
| NW-D5 | NW-REQ-002–003 | Use dedicated flow log storage per region, separate from capture storage where captures need shared key access. More accounts to operate. | Recommended; [PC], [VFL] | TBD |
| NW-D6 | NW-REQ-006 | Migrate NSG flow logs to virtual network flow logs. Disable the old log first to avoid duplicate records, accepting a possible gap. Check the migration script's limits first, because its changes cannot be reverted. | Recommended; [MIG], [VFL] | TBD |

No ADR records a Network Watcher decision.

### Alternatives and variants

| Alternative or variant | Requirement and decision IDs | When it fits | Impact and reason for selection or rejection |
| --- | --- | --- | --- |
| Automatic enablement only | NW-REQ-001, NW-D1 | Diagnostics only, no flow logs or monitors | No charge to enable [OV]; nothing is declared or reviewed. |
| Flow logs without traffic analytics | NW-REQ-002, 005, NW-D2 | Records kept for later investigation | Lower cost; analysis is manual or by another tool. |
| Subnet or NIC flow logs | NW-REQ-002, NW-D2 | Only part of a network needs records | Precedence is NIC, then subnet, then virtual network [VFLM]; coverage is harder to reason about. |
| Opt out of automatic enablement | NW-REQ-001 | Not recommended | Permanent; opting back in needs Azure support [EN]. |
| Diagnostics on demand, no connection monitor | NW-REQ-004, NW-D3 | No path needs continuous testing | Failures are found by users or other monitoring. |

No exception is approved. An exception needs scope, rationale, risk,
compensating controls, accountable approver, review or expiry and evidence.

## Platform design

### Capabilities

From [OV]:

- monitoring: topology view and connection monitor;
- diagnostics: IP flow verify, network security group (NSG) diagnostics, next
  hop, effective security rules, connection troubleshoot, packet capture and
  virtual private network (VPN) troubleshoot;
- traffic: flow logs and traffic analytics.

Connection troubleshoot and NSG diagnostics do not support private Application
Gateway deployments [FAQ].

### Regional instances and lifecycle

- Network Watcher is enabled automatically in a virtual network's region [EN]
  when a network is created or updated there, unless the subscription opted out
  [OV]. Automatic enablement has no charge [OV].
- There is one instance per region per subscription [OV].
- **Deleting an instance deletes all its running operations, historical data
  and alerts, with no way back.** This includes flow logs, connection monitors
  and packet captures in that region [EN].
- The default resource group is `NetworkWatcherRG`. The name and group can be
  customised with PowerShell, the Azure CLI (group only) or REST [FAQ].
- The resource and its child resources cannot be moved across regions [FAQ].
- Instance names differ by how they were created: the portal uses
  `NetworkWatcher_{region}` and the Azure CLI `{region}-watcher` [EN]. Check the
  actual name before importing or referencing one.
- **Inference:** an instance may already exist before a Terraform run, so plan
  to import it or reference it. A `terraform destroy` that owns the instance
  would delete everything under it. **Recommended:** keep the instance in
  separate state with deletion protection, and review any plan that removes it.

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
  supported [VFLM].
- Retention policies need a Standard general-purpose v2 account. A value of 0
  keeps data indefinitely [VFLM]. An account supports 100 retention rules, each
  with up to 10 blob prefixes [VFL].
- Deleting a flow log does not delete the stored data [VFLM].
- Do not edit or delete a flow log blob while ingestion is in progress [VFL],
  [VFLM].
- **Changing or rotating a customer-managed key on the storage account stops
  virtual network flow logs.** Disable and re-enable them [VFL]. Include this
  step in any key rotation procedure.
- Flow log version 5 is available only in West Central US, East Asia and canary
  regions [VFL].

**Coverage gaps.** The unsupported list includes Container Instances, Container
Apps, Logic Apps, Functions, DNS Private Resolver, App Service, SQL Managed
Instance, NetApp Files, Power Platform, MariaDB, and Azure Database for MySQL
and PostgreSQL. The MySQL and PostgreSQL links point to the single server
option only, so check flexible server separately. ExpressRoute FastPath traffic
is not recorded when flow logging is enabled on the ExpressRoute gateway subnet
[VFL].

Outbound flows from VMs to an ExpressRoute circuit are also not recorded when
flow logging is enabled on the ExpressRoute gateway subnet. Record them at the
VM's subnet or network interface instead [VFL]. Capturing traffic at private
endpoint network interfaces is not currently supported [VFL].

### Traffic analytics

- Processing runs every 60 minutes by default, or every 10 minutes if chosen
  [FAQ].
- Its region support differs from flow log support; a workspace in another
  supported region can be used [TA].
- It creates data collection rule and endpoint resources prefixed `NWTA`.
  Changing them may break it [RB].
- Ingestion to a workspace behind a network security perimeter is not supported
  [FAQ].
- Disable traffic analytics before, or in the same command as, disabling its
  flow log [VFLM].

### Connection monitor

- Sources can be Azure VMs, scale sets and Azure Arc-enabled on-premises hosts.
  Destinations need no extension [CM].
- The Log Analytics agent is no longer supported for monitoring on-premises
  machines [CM].
- Coverage levels from Low to Full select a percentage of the instances in a
  compound resource. Endpoint status is re-evaluated once every 24 hours [CM].
- Connection monitor (classic) is no longer available [CM].
- For Arc endpoints, the Log Analytics workspace must be in the same region as
  the endpoint [FAQ].

### Agent and network requirements

- Connection monitor, packet capture and the connection troubleshoot
  connectivity test need the Network Watcher Agent extension [FAQ].
- The agent needs outbound TCP to `169.254.169.254` port 80 and
  `168.63.129.16` port 8037, and connectivity to storage to upload captures
  [AG].
- The extension is not supported on AKS clusters (stated on the Linux version
  of the page) [AG].
- Subnets in new virtual networks default to private for API versions released
  after 31 March 2026, and in the portal; existing networks are not changed
  [DOA]. VMs in a private subnet can still reach Azure Storage accounts in the
  same region without an explicit outbound method [DOA]. **Inference:** capture
  uploads to same-region storage then need none, while other public or
  cross-region destinations, including test destinations, may need an explicit
  outbound path; see [NAT Gateway](../networking/nat-gateway-platform.md).
- Flow logs can write to storage with a private endpoint. Service endpoints
  need no extra configuration. A firewalled account must allow trusted Azure
  services, and it can log 403 errors because the service tries a key and then
  a token [FAQ].

### Identity and access

Owner, Contributor, Network Contributor or a custom role with the listed
actions can use Network Watcher. Network Contributor does not include some
Storage, Compute, Log Analytics, data collection rule and endpoint actions.
Packet capture also lists `Microsoft.Compute/virtualMachines/Write`, and flow
logs list storage key or shared access signature actions [RB].

**Recommended:** grant a custom role for diagnostics, separate from the right
to change flow logs or read stored data.

Packet capture needs key access on the storage account for the shared access
signature it uses; otherwise captures are saved only to the VM's local disk
[PC]. **Inference:** this conflicts with a standard that disables shared key
access. Apply the documented fallback or exception clause of
[GR-002](../../guardrails/GR-002-encryption-and-tls.md), or keep captures local
and collect them by an approved route.

### Data, zones and regions

- The service is zone-resilient by default, with no configuration [FAQ].
- It is regional [EN]. No cross-region failover statement was found.
- It does not store customer data except for connection monitor, which is
  stored in a single region [FAQ].
- Flow log storage resilience follows the account's redundancy setting.

### Monitoring and alerts

- Connection monitor provides `ChecksFailedPercent`, `RoundTripTimeMs` and
  `TestResult` metrics for metric alerts with action groups [CM].
- Its data is stored in Log Analytics. The connection monitor page says Azure
  Monitor keeps metrics for only 30 days by default; this was not cross-checked
  [CM].
- Traffic analytics has no built-in alerting; use log search alerts [FAQ].
- Resource logs and activity log coverage for Network Watcher itself are
  unverified.

### Cost

- Flow logs are charged per GB collected, with 5 GB free per month per
  subscription. Traffic analytics is charged per GB processed with no free
  tier. Storage is charged separately [VFL].
- Gateway traffic is included in flow logs and can raise volume [VFL].
- **Microsoft recommends** disabling NSG flow logs before enabling virtual
  network flow logs, to avoid duplicate records and extra cost [VFL].
- Workspace retention of the enhanced logs is free for the first 31 days, or 90
  days with Microsoft Sentinel. The same page notes storage transaction charges
  from traffic analytics, stated for NSG flow logs [FAQ].
- Connection monitor, diagnostic and packet capture prices were not checked.

### Retirements and changes

- NSG flow logs retire on 30 September 2027. New ones can no longer be created.
  Existing flow log resources are deleted after that date; stored records
  remain [OV], [MIG].
- After the retirement date, traffic analytics enabled for NSG flow logs is no
  longer supported [MIG].
- The migration script does not support environments with PaaS solutions where
  NSG flow logs are in your subscription but the target resources are in other
  subscriptions. Once you accept its changes, you cannot revert them [MIG].
- **Recommended:** inventory NSG flow logs now, and move any consumers, queries
  and retention rules that depend on them. Review the script's proposed changes
  before accepting, migrate unsupported cases by hand, and confirm that records
  and analytics arrive afterwards so no logging gap goes unnoticed.
- Agent version `1.4.4064.1` was the latest listed; automatic upgrade can take
  up to 30 days. The supported operating system list still includes
  distributions past end of life, so it is not a support statement from the
  distribution owner [AG].

### Source conflicts and unchecked items

| Topic | Conflict or gap | Treatment here |
| --- | --- | --- |
| On-premises connection monitor | The page still tells users to enable the legacy Network Performance Monitor solution and mentions Log Analytics agents, while saying that agent is unsupported | Conflicting; do not follow the legacy steps; use Arc-enabled hosts and verify |
| MySQL and PostgreSQL flow logging | Unsupported entries link to single server only | Verify flexible server for the intended design |
| Not checked | SLA, other prices, regional availability, resource logs, a reliability guide beyond the FAQ, Azure security baseline | Verify before use |

### Building blocks and interfaces

| Building block or service | Platform role and requirement IDs | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Network Watcher instance | Regional diagnostics; NW-REQ-001 | Azure management plane | Network owner; no component |
| Flow logs and traffic analytics | Traffic evidence; NW-REQ-002 | Storage, Log Analytics | Network owner; [example](../../../infra/terraform/examples/virtual-network/README.md) only |
| Connection monitor and agent | Path testing; NW-REQ-004 | VM or Arc extension, alerts | Network and host owners; unverified |
| Storage and workspace | Traffic data; NW-REQ-002–003, 005 | Access, retention, encryption | Data and security owners; unverified |

### Enterprise integration

| Integration area | Interface, dependency and scope | Platform, enterprise and consumer responsibilities | Evidence or gap |
| --- | --- | --- | --- |
| Landing zone | Subscriptions, regions, resource groups, state | Enterprise supplies scope; platform manages instances | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a scaffold |
| Identity | Diagnostic and data reader roles | Identity team assigns; platform reviews | Untested |
| Networking | Agent outbound paths, storage access, DNS | Network owner supplies; host owners install the agent | Untested |
| Governance | Flow log policy, tags, exceptions | Governance and security owners decide | No assignment |
| Monitoring | Workspace, alerts, incident routing | Operations supplies; consumers supply contacts | [Central monitoring](../../patterns/management/central-monitoring.md) maps no Network Watcher alerts |

## Security and threat model

Assets are flow records, packet captures, connection monitor data, network
configuration and the identities that can run diagnostics. Trust boundaries are
operator to management plane, host to storage, and storage and workspace to
their readers. No formal threat model or risk acceptance exists.

| Threat or risk ID | Requirement and control | Mitigation and owner | Tests and evidence | Residual risk |
| --- | --- | --- | --- | --- |
| NW-T1: traffic data read by the wrong people or kept longer than allowed | NW-REQ-002–003; GR-002 covers encryption and authentication only. No guardrail states a retention requirement | Scoped roles and retention rules; security and data owners | Allowed, denied and retention tests missing | Acceptance TBD |
| NW-T2: network failure goes unnoticed | NW-REQ-004 | Monitors and alerts; operations owner | Break a test path and confirm the alert; missing | Untested paths remain blind; acceptance TBD |
| NW-T3: instance deleted, removing logs, monitors and history | NW-REQ-001, 006 | Restricted delete rights, separate state; platform owner | Denied delete test missing | Privileged error remains; acceptance TBD |
| NW-T4: flow logs stop after a key rotation | NW-REQ-002 | Re-enable step and a missing-data alert; storage and operations owners | Rotation rehearsal missing | Records lost while stopped; acceptance TBD |
| NW-T5: shared key access for captures exposes storage | NW-REQ-003, GR-002 | Separate account, key rotation, approved exception; security owner | Exception record missing | Key holder can read captures; acceptance TBD |
| NW-T6: traffic assumed recorded is not | NW-REQ-002 | Record coverage gaps and other evidence sources; log VM subnets or interfaces for outbound ExpressRoute flows; network owner | Coverage review missing | ICMP, private endpoint interfaces and unsupported services stay unrecorded; acceptance TBD |

## Patterns

| Pattern and readiness | Design parts used | Requirement IDs | Dependencies and gap |
| --- | --- | --- | --- |
| [Virtual network](../../patterns/networking/virtual-network.md) | [Flow logs](#virtual-network-flow-logs) | NW-REQ-002 | Its example can add a flow log, off by default |
| [Central monitoring](../../patterns/management/central-monitoring.md) | [Monitoring](#monitoring-and-alerts) | NW-REQ-004 | Network Watcher alerts not mapped |
| No Network Watcher pattern exists | Instances, storage, monitors, access | NW-REQ-001, 003, 005–006 | Engineering owner to define |

## Well-Architected Framework and evidence

Microsoft publishes no Azure Well-Architected service guide for Network Watcher
([service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/),
checked 2026-12-08). The grouping below is this repository's synthesis of
product documentation, not a Microsoft assessment or certification.

| Pillar | IDs | Design response | Trade-off or gap |
| --- | --- | --- | --- |
| Reliability | NW-REQ-004, NW-D3 | Monitor agreed paths; protect the instance | No cross-region failover statement; targets missing |
| Security | NW-REQ-003, NW-D4–D5 | Scoped roles, protected storage, recorded exceptions | Shared key need for captures; no threat model |
| Cost Optimization | NW-REQ-005, NW-D2 | Choose logged networks, analytics and retention; avoid duplicates | Volumes and prices partly unchecked |
| Operational Excellence | NW-REQ-006, NW-D1, D6 | Declared instances, migration, runbooks | No component or runbook |
| Performance Efficiency | NW-REQ-005, NW-D3 | Plan monitors and captures within limits | Demand not measured |

## Operating model and consumer lifecycle

| Activity | Platform responsibility | Consumer or dependency responsibility | Evidence or action |
| --- | --- | --- | --- |
| Onboarding | Confirm region, add flow log and monitors, grant access | Supply flow log need, paths, retention and contacts; install agent | No runbook |
| Operations | Watch alerts, check logs still arrive, manage cost and agent versions | Report failures; act on findings | Thresholds TBD |
| Change and transition | Plan key rotation, NSG migration and analytics changes | Test queries and dashboards that use the logs | No migration plan |
| Exceptions and deprecation | Review shared key and logging exclusions | Accept risk through the accountable authority | None approved |
| Offboarding | Remove monitors and flow logs; apply authorised retention to stored data | Confirm records are no longer needed | Deleting a flow log leaves its data [VFLM] |

## Deployment and guardrails

This repository has no Network Watcher module, pattern, deployment root or
Terragrunt unit. The
[virtual network example](../../../infra/terraform/examples/virtual-network/README.md)
can add a flow log to an existing Network Watcher and storage account, with
optional traffic analytics. It is off by default, and the
[recorded Azure test](../../../infra/tests/azure/README.md) did not cover flow
logs.

Azure Verified Modules lists a Terraform resource module,
`avm-res-network-networkwatcher`, at version 0.4.0 in its
[index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/)
(Microsoft-maintained, outside Microsoft Learn; checked 2026-12-08). Its
contents were not inspected.

| Requirement and guardrail | Checkov, OPA and Azure Policy coverage | Gap and owner |
| --- | --- | --- |
| NW-REQ-003, [GR-001](../../guardrails/GR-001-network-isolation.md) | None for flow log or capture storage | Private access and flow record; network and policy owners |
| NW-REQ-003, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | None for this design | Encryption, authentication and shared key exception; security and policy owners |
| NW-REQ-005, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | None for Network Watcher resources | Tag values and controls; governance owner |

Two built-in policies exist, and this repository implements or assigns neither
[POL]:

- "Audit flow logs configuration for every virtual network";
- "Deploy a flow log resource with target virtual network"
  (`DeployIfNotExists` or `Disabled`; retention default 30 days; needs
  Contributor or Owner).

Review the deploying identity's rights and the retention default before
assigning the second.

## Promotion gates and acceptance

Recommended gates, not an agreed governance model.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Scope, requirements, conflicts and open items | Architecture owner; open |
| Architecture approval | Logging scope, access model, threat model and responsibilities | Architecture, security and operations; open |
| Deployable | Component, controls, tests and runbook at a recorded revision | Engineering, security and operations; open |
| Environment verification | Authorised flow log, alert, access and capture tests | Environment owners; no deployment performed |

## Validation checklist

- [ ] Confirm regions, logging scope, retention, targets and owners.
- [ ] Recheck sources, coverage gaps and region support.
- [ ] Test allowed and denied access to diagnostics and stored data.
- [ ] Break a monitored path and confirm the alert.
- [ ] Rehearse key rotation and NSG flow log migration.
- [ ] Render and review the diagrams.

## Open items

| Item ID | Related IDs | Gap or risk | Owner | Status |
| --- | --- | --- | --- | --- |
| NW-OPEN-001 | NW-REQ-002–003, NW-D2, D4 | Logging scope, access, retention, targets and register entry not agreed | Network, security and architecture owners | Open |
| NW-OPEN-002 | NW-D1, D5 | No deployment component or policy coverage | Engineering owner | Open |
| NW-OPEN-003 | NW-T1–T6 | No threat model, risk acceptance or shared key exception decision | Security owner | Open |
| NW-OPEN-004 | NW-REQ-006, NW-D6 | NSG flow log inventory and migration due before 30 September 2027 | Network owner | Open |
| NW-OPEN-005 | NW-REQ-004 | No agreed paths, thresholds or runbook | Operations owner | Open |

## Related artefacts and sources

- Reference architectures: [Azure Monitor](azure-monitor-platform.md),
  [NAT Gateway](../networking/nat-gateway-platform.md),
  [network security and inspection](../networking/network-security-inspection-platform.md).
- Patterns: [virtual network](../../patterns/networking/virtual-network.md),
  [central monitoring](../../patterns/management/central-monitoring.md).
- Guardrails: GR-001, GR-002 and GR-003 above.
- Service guide and selection guide: none identified in this repository.

Microsoft Learn sources, checked 2026-12-08:

- [OV] — [Network Watcher overview](https://learn.microsoft.com/en-us/azure/network-watcher/network-watcher-overview)
- [EN] — [Enable or disable Network Watcher](https://learn.microsoft.com/en-us/azure/network-watcher/network-watcher-create)
- [FAQ] — [Frequently asked questions](https://learn.microsoft.com/en-us/azure/network-watcher/frequently-asked-questions)
- [VFL] — [Virtual network flow logs](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview)
- [VFLM] — [Manage virtual network flow logs](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-manage)
- [POL] — [Flow log policies](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-policy)
- [TA] — [Traffic analytics](https://learn.microsoft.com/en-us/azure/network-watcher/traffic-analytics)
- [CM] — [Connection monitor](https://learn.microsoft.com/en-us/azure/network-watcher/connection-monitor-overview)
- [PC] — [Packet capture](https://learn.microsoft.com/en-us/azure/network-watcher/packet-capture-overview)
- [AG] — [Manage the Network Watcher Agent](https://learn.microsoft.com/en-us/azure/network-watcher/network-watcher-agent-manage)
- [RB] — [Permissions](https://learn.microsoft.com/en-us/azure/network-watcher/rbac-permissions)
- [MIG] — [Migrate NSG flow logs](https://learn.microsoft.com/en-us/azure/network-watcher/nsg-flow-logs-migrate)
- [DOA] — [Default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access)
