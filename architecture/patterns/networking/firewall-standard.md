---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-03-13'
---

# Inspect traffic between workload spokes with Azure Firewall

Guidance, version 0.1, 13 December 2026. The proposed owner is the network security platform owner.
The [pattern catalogue](../../pattern-catalogue.md) lists this as `networking-firewall-standard`.
Four Terraform examples cover parts of the design. The landing zone joins them for offline testing. Forwarding remains blocked. There is no saved deployment plan or Azure test result.

## Use this pattern?

Use this design when two workload virtual networks (VNets) need an approved connection through a shared hub.
A [network security group (NSG)](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview) filters new connections at a subnet or network interface.
[Azure Firewall](https://learn.microsoft.com/azure/firewall/firewall-faq) evaluates traffic that the routes actually send through the hub.
Use both controls. Keep the spokes free of direct peering and route requests and replies through the same firewall.

Use a network rule that preserves the client address between private workload spokes.
Verify the actual [source network address translation (SNAT) policy](https://learn.microsoft.com/azure/firewall/snat-private-range) for each destination.
Application rules always translate the source. They need a separate review of the destination filter and reply path.

Choose the path using the [networking guide](../../tech-select-guide/technology-selection-guide-networking.md) and [inspection architecture](../../reference-architectures/networking/network-security-inspection-platform.md).
This design excludes public ingress, internet egress, managed hubs, third-party appliances and application authorisation.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| A local boundary meets the approved need | A shared firewall adds cost and a failure dependency | Document the direct path and test its NSGs separately. |
| A client must reach a managed service privately | The endpoint and name resolution need their own design | Start with [Private Link](privatelink-standard.md). Apply the endpoint check below if inspection is required. |
| Decryption is mandatory | This path does not decrypt traffic | Assess [Premium features](https://learn.microsoft.com/azure/firewall/features-by-sku) and approve certificate trust before extending the design. |

Estimate firewall hours and processing, peering traffic, log collection, storage and analytics. Allocate shared costs to consumers. No price or budget has been agreed.

### What you supply

The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) builds networks and peerings by default. Its optional inspection input binds both workload subnets to the firewall path.

| Input | What to give | From |
| --- | --- | --- |
| Flow matrix | Stable flow identifier, source, destination, direction, protocol, ports, purpose, owner and inspection decision. Include platform dependencies and prohibited test cases. | Workload and security owners |
| Path | Region, non-overlapping prefixes, workload subnets, hub firewall subnet, both next hops, peering directions and expected name resolution | Network owner |
| Firewall and return path | Record the rule type, expected and observed source at each NSG and reply destination for each flow. | Network and security owners |
| Controls | Reviewed NSG and firewall rule references, risk-selected threat controls, transport requirements and dated exceptions | Security owner |
| Service targets | Peak flows, throughput, tolerated outage, recovery target, zone needs, log destination and retention, alert thresholds, cost allocation and budget | Operations and cost owners |
| Deployer identity | Define minimum write scopes separately for rules, routes and peerings. Review inherited permissions. The inspection permissions remain undefined. | Identity owner |
| State backend | Choose protected remote state and recovery procedures. Keep each peering and subnet association in one state. The current root has no backend block. | Platform owner |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Remove a spoke or replace its path | Connectivity can stop or bypass inspection | Review [planned deletions](../../../infra/terraform/environments/reference-landing-zone/README.md#what-it-can-break), rehearse restoration and verify both directions before retiring the old path. |
| Remove an NSG allow rule | [Existing sessions can continue](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview) | Decide how to close existing sessions. Prove revocation with a fresh connection. |
| Retire legacy flow logging | [Azure removes NSG flow log resources after 30 September 2027](https://learn.microsoft.com/azure/network-watcher/nsg-flow-logs-overview). Stored records retain their configured expiry. | Preserve required records and verify replacement collection before deleting the old resource. |
| Accept the [flow log migration script](https://learn.microsoft.com/azure/network-watcher/nsg-flow-logs-migrate) changes | The script no longer offers rollback after acceptance. | Check the analysis report and migration summary before accepting. |

## Logical diagram

The request crosses the hub firewall on the way to the service. The return path crosses the same firewall.

**Proposed spoke-to-spoke flow** · guidance 0.1 · 13 December 2026 · proposed owner as above.
[Mermaid source](../../diagrams/firewall-standard-logical.mmd) and
[editable draw.io diagram](../../../docs/diagrams/firewall-standard-logical.drawio.svg).

![The request and reply pass through both subnet controls and the same hub firewall](../../../docs/diagrams/firewall-standard-logical.drawio.svg)

<details>
<summary>See the same flow in Mermaid</summary>

```mermaid
flowchart TB
  accTitle: Proposed inspection between workload spokes
  accDescr: A client request crosses subnet controls and the shared hub firewall. Its reply returns through the same firewall.
  subgraph A["Workload A trust boundary"]
    C["Workload client"]
    S["Source subnet NSG"]
  end
  subgraph H["Shared hub trust boundary"]
    F["Azure Firewall and policy"]
  end
  subgraph B["Workload B trust boundary"]
    D["Destination subnet NSG"]
    W["Workload service"]
  end
  C -->|"Request"| S
  S -->|"Forward route"| F
  F -->|"Inspected request"| D
  D -->|"Allowed request"| W
  W -->|"Response"| D
  D -->|"Return route"| F
  F -->|"Inspected response"| S
  S -->|"Response"| C
```

</details>

The NSG symbols mark checks at the two subnets. The firewall is the routing hop.
Arrows show the request and reply. The workload teams own the client and service.
All controls and routes shown are proposed. A new connection from the destination needs a separate decision.

## Assumptions, dependencies and constraints

The design assumes a regional hub and two workload spokes.
**The current foundation blocks this path.** The overlay can record an exception to HUB-STD-007.
If the overlay requests forwarding without an active exception, validation fails.
With an active exception it returns `BLOCKED` and generates no inputs.
It also rejects direct spoke-to-spoke flows. The plan control requires a known false value.
Keep the existing checks in place until the model, engineering inputs and controls agree.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| [VNet standard](../../standards/virtual-network.yaml) and [wrapper](../../../infra/terraform/modules/networking/virtual-network/main.tf) | Network engineer | Match `network_security_group_id` and `route_table_id` to each workload subnet. The wrapper attaches existing resources. It creates no rules or routes. Leave [AzureFirewallSubnet](https://learn.microsoft.com/azure/firewall/firewall-faq) free of a subnet NSG. |
| [Hub standard](../../standards/hub-spoke-platform.yaml) | Network architect | Check paths, both routes and forwarding directions against HUB-STD-003, HUB-STD-005 and HUB-STD-007. [Peering creates system routes](https://learn.microsoft.com/azure/virtual-network/virtual-networks-udr-overview) for peer prefixes. It does not select the firewall as the next hop between spokes. |
| Spoke onboarding | Spoke owner | Before peering, sign off the flow list, address allocation and named spoke owner together (HUB-STD-024). |
| Route and peering ownership | Platform owner | Name one owner per route table. Give each managed table and peering exactly one Terraform state writer (HUB-STD-028 and HUB-STD-029). |
| [Foundation model](../../models/hub-spoke-foundation.yaml) and [overlay](../../../schemas/organisation-overlay.schema.json) | Architecture owner | The model excludes a hub firewall and route tables. The flow schema lacks per-flow protocol and owner. The [validator](../../../scripts/check_overlay.py) rejects spoke-to-spoke flows and emits no subnet inputs. |
| [Peering settings](../../../infra/terraform/environments/reference-landing-zone/main.tf) and [plan control](../../../infra/policy-as-code/opa/vnet/HUB_STD_007.rego) | Engineering and policy owners | Inspection selects two spokes. Leave the separate global switch off. Open Policy Agent requires `allow_forwarded_traffic` to be known and false on each retained peering. |
| [Private connectivity](../../standards/private-connectivity.yaml) | Endpoint owner | For an endpoint extension, check private name resolution, [subnet policies, the endpoint route and SNAT](https://learn.microsoft.com/azure/private-link/inspect-traffic-with-azure-firewall). The VNet wrapper exposes no endpoint policy setting. |

For inspected private endpoints, Microsoft recommends application rules where supported.
When using network rules for these endpoints, configure SNAT for return symmetry.
Verify the effective endpoint route and the translated source before testing a denial.
Do not reuse the source-preserving spoke design unchanged.

## Build it

The [hub test](../../../infra/tests/azure/hub-spoke-platform/evidence-2026-12-11.md) treated enabled forwarding as drift.
Keep that check and the plan policy in force. The present baseline cannot deploy this path.

### Review the four components separately

| Offline example | What the mock plan checks | What the network owner must verify |
| --- | --- | --- |
| [Network security group](../../../infra/terraform/examples/network-security-group/README.md) | Each allow rule has a flow reference. Lower priority rules deny other traffic to and from named peers. | Check both subnet associations, actual peer coverage, platform traffic and effective rules. |
| [Route tables](../../../infra/terraform/examples/route-table/README.md) | Two tables point opposite subnet prefixes to the same appliance IP. Gateway route propagation is off. | Check learned routes before any association. Stop if suppressing them would remove a required path. |
| [Firewall policy](../../../infra/terraform/examples/firewall-policy/README.md) | A standalone Standard policy sets threat intelligence to Deny. It creates no allow rules. | Review the risk decision and required rule collections. The policy alone cannot permit the application flow. |
| [Azure Firewall](../../../infra/terraform/examples/azure-firewall/README.md) | The Standard firewall uses a supplied policy, dedicated subnet and public IP. | Confirm zone compatibility, address ownership, capacity, logging and running cost. |

### Review the proposed integration

Use the policy ID on the firewall and its private IP as the next hop in both tables.
The subnet owner maps each table and NSG ID to the correct workload subnet.
Keep the firewall subnet separate. Check for circular dependencies before connecting
module outputs. The root includes a mock example for this plan. Do not deploy the examples.

1. **Confirm the boundary.** From the repository root, run `python3 scripts/check_overlay.py overlay/example`. Expect `BLOCKED` for missing inputs. Never deploy the synthetic overlay.
2. **Reconcile the path.** Map each approved flow to both subnet filters, the firewall policy, both [user-defined routes](https://learn.microsoft.com/azure/well-architected/service-guides/azure-firewall) and required peering directions. Reject unowned flows, route gaps and unrelated forwarding changes.
3. **Check rule order.** Review [Azure Virtual Network Manager security admin rules](https://learn.microsoft.com/azure/virtual-network-manager/concept-security-admins) first. An Always Allow rule can bypass NSG denies. Put narrow approved NSG allows first. Deny other peer traffic by peer prefix before default allows. Preserve approved local and platform traffic (HUB-STD-004).
4. **Test the NSG component separately.** Give each rule a flow reference. Mock a permitted case. Reject ambiguous priorities, unapproved broad access and missing ownership. Check the association in the integrated plan. A component pass covers only the tested inputs.
5. **Test the composition offline.** Require failures for a missing return route, a direct bypass, a missing firewall policy and a changed unrelated spoke. Check that the approved case passes without disabling existing controls.
6. **Save and check the plan.** Record the root, input revision, module versions, policy results and plan digest. Reject unexpected replacements, wider access or unknown route targets. Only the authorised operator may apply that reviewed plan later.
7. **Test the path in an authorised environment.** Use the cases below. Capture the revision, timestamp, flow ID, expected and observed outcomes and sanitised evidence. Keep private inputs, raw logs and plans outside the public repository.

| Case | Evidence required to pass |
| --- | --- |
| Approved new connection | Client completes the transaction with approved encryption. Match both effective routes and the firewall record. Each subnet sees the expected source and the service replies to the expected address. |
| Local and platform access | Approved local and platform flows still succeed. Each unapproved peer flow fails before the default allow can match. |
| Local denial | A fresh prohibited connection fails. Effective rules and flow evidence identify the expected NSG. A timeout alone proves nothing. |
| Firewall denial | A separate controlled test reaches the firewall and is denied there. Correlate the rule, flow and time. An earlier NSG denial cannot prove this case. |
| Bypass and return | No alternate route reaches the service outside inspection. Test the reply and an independently initiated reverse connection against their distinct decisions. |
| Recovery and handback | Restore the reviewed policy and routes. Repeat allow and deny cases, measure recovery time, confirm alert delivery and check for drift. Record cleanup and residual cost for a disposable test. |

## Requirement inheritance

The [network security and inspection standard](../../standards/network-security-inspection.yaml) contains 15 musts and two recommendations. Inherited means the design carries the obligation when applicable. No row claims a passed test.
The [guardrail register](../../standards/all-resources/coverage.yaml) and [VNet controls](../../../infra/policy-as-code/VNet.md) distinguish association checks from rule enforcement.

| ID | Disposition | Reason |
| --- | --- | --- |
| NSI-STD-001 | Inherited | Obtain owner review of every permitted row in the full flow matrix. |
| NSI-STD-002 | Inherited | Compare effective subnet and interface rules, including defaults and platform flows, with the matrix. |
| NSI-STD-003 | Inherited | Pair each permitted test with a fresh prohibited attempt and identify the point of denial. |
| NSI-STD-004 | Inherited | Match each inspected flow to its effective next hop and firewall decision. |
| NSI-STD-005 | Inherited | Correlate the same connection with both effective routes and its firewall record. |
| NSI-STD-006 | Inherited | If an endpoint joins the path, verify its subnet policies and routes, then obtain a firewall denial record for the endpoint. |
| NSI-STD-007 | Inherited | Compare direct and inherited write assignments with approved roles and scopes. |
| NSI-STD-008 | Inherited | Record negotiated transport encryption or the approved GR-002 exception for each affected path. |
| NSI-STD-009 | Inherited | Before Transport Layer Security (TLS) inspection, approve trust distribution, exclusions, rotation and client compatibility tests. This design excludes decryption. |
| NSI-STD-010 | Inherited | Match tier limits and zone support to peak demand and failure scenarios. Measure failover under agreed load. |
| NSI-STD-011 | Inherited | Restore reviewed rules and routes, then retain fresh allowed and denied results. |
| NSI-STD-012 | Inherited | Confirm applicable flow and firewall events reach approved destinations with the required retention. |
| NSI-STD-013 | Inherited | Operations should test delivery of health and capacity alerts at agreed thresholds. |
| NSI-STD-014 | Inherited | Enable applicable risk-selected threat controls. Verify detection or blocking with an approved benign test. |
| NSI-STD-015 | Inherited | Where legacy logs exist, confirm VNet collection before removing the old logging resources. |
| NSI-STD-016 | Inherited | After each rule change, record fresh allow and deny results and the treatment of existing sessions. |
| NSI-STD-017 | Inherited | The cost owner should reconcile billed processing, capacity, telemetry and consumer allocation against the agreed budget. |

## Run it

Agree ownership before adoption. Network operations should restore routes. Security reviews rules and exceptions. Workload owners verify transactions.
Configure [diagnostic settings](https://learn.microsoft.com/azure/firewall/monitor-firewall) to collect firewall resource logs at the approved destination.
Stop on any unexpected or unknown result. Escalate to network operations and security with the affected flow, evidence and change reference.

| Alert | Signal | Response |
| --- | --- | --- |
| Inspection unavailable or saturated | Agreed health and capacity thresholds | Confirm impact with the permitted test. Escalate to the network owner and preserve denials. |
| Peering, route or NSG change | A change differs from the approved flow matrix | Alert the named owner under HUB-STD-018. Compare the change with its approval and recheck both paths. |
| Missing evidence or unexpected access | Missing test events, changed next hop or unexpected allow | Check log delivery, effective rules and both routes. Pause promotion. |

| Change | How to do it safely |
| --- | --- |
| Policy or routing change | Keep a reviewed rollback version. Restore both directions together and repeat the fresh connection tests. |
| Legacy logging migration | Confirm the legacy logs are disabled and the replacement VNet logs are collecting traffic. Measure any collection gap. Verify new records before deleting the disabled resource. |
| Decommission | Obtain consumer sign-off, withdraw dependent paths safely, confirm isolation, then retire shared resources only when no consumers remain. Preserve required logs. |

The [hub](../../runbooks/hub-spoke-platform.md) and [VNet](../../runbooks/virtual-network.md) runbooks cover dependencies. Use the [operating procedure](../../runbooks/network-security-inspection-operations.md) for inspection recovery. Rehearsal remains outstanding.

## Gaps and limits

No policy suite, release or Azure test kit proves this inspection path.
The NSG module supplies local filtering only. It cannot establish firewall traversal, route symmetry, application encryption or recovery.
The region, tier, redundancy, capacity, threat settings, test budget and operational targets require owner decisions.

## Sources

- [Microsoft evidence for this pattern](../../../sources/claims/firewall-standard.yaml) and [resource coverage](../../resource-coverage.yaml). The product evidence covers published behaviour only.
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) recommends the topology. It does not select or approve a firewall.
