---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Reconnect SignalR clients without losing durable state

Guidance version 0.1, 13 December 2026. Proposed owner is the integration service owner. Azure tests have not run for this profile.

**A disconnected client can miss updates. Keep a sequence number and an authoritative snapshot outside the connection.**

## Use this pattern?

Use Default mode with an application server handling negotiation. Authorise each group join and store the durable business state in the application.
[New SignalR workloads should choose Default or Serverless](https://learn.microsoft.com/en-us/azure/azure-signalr/concept-service-mode).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-app-communication.md) and the [reference architecture](../../reference-architectures/integration/azure-application-communication-platform.md) to check fit.
Use SignalR Service for live application updates. Notification Hubs and Web PubSub are architecture review candidates.

| Outside this profile | Decision |
| --- | --- |
| Azure Communication Services, staff email and Teams are out of scope. | Revisit the service choice with the workload owner before committing capacity. |

Estimate concurrent connections, service units and message volume against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm trusted origins, connection limits, token lifetime and the state refresh endpoint. Exclude background push notifications from this live path. | Integration service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

A disconnected client can miss updates. Keep a sequence number and an authoritative snapshot outside the connection.
[Disabling SignalR access keys deletes current keys](https://learn.microsoft.com/en-us/azure/azure-signalr/signalr-concept-authorize-azure-active-directory).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Reconnect SignalR clients without losing durable state. The service owner checks the scope and operations checks the outcome.](../../diagrams/integration-appcommunication-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/integration-appcommunication-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm trusted origins, connection limits, token lifetime and the state refresh endpoint. Exclude background push notifications from this live path.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Confirm trusted origins, connection limits, token lifetime and the state refresh endpoint. Exclude background push notifications from this live path.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Use Default mode with an application server handling negotiation. Authorise each group join and store the durable business state in the application.
4. Disconnect a synthetic client, change its data and reconnect. Verify it refreshes missing state and cannot join another user's group.

## Requirement inheritance

Apply the [resource standard](../../standards/application-communication.md) at the stated level. The [operating procedure](../../runbooks/application-communication-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| ACOM-STD-001 | Not applicable | The selected path uses SignalR, without Notification Hubs or Web PubSub. |
| ACOM-STD-002 | Not applicable | The selected path uses SignalR, without Notification Hubs or Web PubSub. |
| ACOM-STD-003 | Inherited | [Operator check 003](../../runbooks/application-communication-operations.md) applies under the condition in the standard. Check the mode matches the application design and exercise a real client negotiation. |
| ACOM-STD-004 | Inherited | [Operator check 004](../../runbooks/application-communication-operations.md) applies under the condition in the standard. Verify private name resolution and client connectivity from the approved network. |
| ACOM-STD-005 | Inherited | [Operator check 005](../../runbooks/application-communication-operations.md) applies under the condition in the standard. Verify public access is off and a connection from outside the private boundary fails. |
| ACOM-STD-006 | Inherited | [Operator check 006](../../runbooks/application-communication-operations.md) applies under the condition in the standard. Inspect the route, compensating controls, accountable approver and review date for each unavoidable public path. |
| ACOM-STD-007 | Inherited | [Operator check 007](../../runbooks/application-communication-operations.md) applies under the condition in the standard. Try a different user's group or tag and verify the backend denies access before creating membership. |
| ACOM-STD-008 | Not applicable | The selected path uses SignalR, without Notification Hubs or Web PubSub. |
| ACOM-STD-009 | Inherited | [Operator check 009](../../runbooks/application-communication-operations.md) applies under the condition in the standard. Test Entra access first and confirm the old key fails after cutover. |
| ACOM-STD-010 | Not applicable | The selected path uses SignalR, without Notification Hubs or Web PubSub. |
| ACOM-STD-011 | Not applicable | The selected path uses SignalR, without Notification Hubs or Web PubSub. |
| ACOM-STD-012 | Inherited | [Operator check 012](../../runbooks/application-communication-operations.md) applies. Confirm secure web or socket connections reject invalid certificates and plaintext traffic. |
| ACOM-STD-013 | Inherited | [Operator check 013](../../runbooks/application-communication-operations.md) applies under the condition in the standard. Drop each connection in turn and verify authorised updates resume without manual action. |
| ACOM-STD-014 | Not applicable | The selected path uses SignalR, without Notification Hubs or Web PubSub. |
| ACOM-STD-015 | Inherited | [Operator check 015](../../runbooks/application-communication-operations.md) applies. Restore endpoint configuration, access and dependencies in isolation and confirm a test delivery meets [adopter input, recovery target]. |
| ACOM-STD-016 | Inherited | [Operator check 016](../../runbooks/application-communication-operations.md) applies. Trace a synthetic message to the intended client and verify an alert fires if delivery stalls. |
| ACOM-STD-017 | Inherited | [Operator check 017](../../runbooks/application-communication-operations.md) applies. Test denied connections and confirm the responder receives the service and failure reason without exposing tokens. |
| ACOM-STD-018 | Inherited | [Operator check 018](../../runbooks/application-communication-operations.md) applies. Send each supported client version a candidate message and compare its result with the expected behaviour. |
| ACOM-STD-019 | Inherited | [Operator check 019](../../runbooks/application-communication-operations.md) applies. Compare observed throttling and latency at [adopter input, peak demand] with the approved limits. |
| ACOM-STD-020 | Inherited | [Operator check 020](../../runbooks/application-communication-operations.md) applies under the condition in the standard. Check cost_centre, owner, environment and data_classification against the approved values on each resource. |
| ACOM-STD-021 | Not applicable | The selected path uses SignalR, without Notification Hubs or Web PubSub. |
| ACOM-STD-022 | Not applicable | The selected path uses SignalR, without Notification Hubs or Web PubSub. |
| ACOM-STD-023 | Not applicable | The selected path uses SignalR, without Notification Hubs or Web PubSub. |
| ACOM-STD-024 | Inherited | [Operator check 024](../../runbooks/application-communication-operations.md) applies. Compare connection peaks, recipients per message and push volume as applicable with the chosen service tier and actual charges. |

## Run it

For an update gap correlate negotiation failures, server connections, disconnects and the client's last sequence number.
Use the [recovery procedure](../../runbooks/application-communication-operations.md). Restore the previous negotiation endpoint, reconnect clients with jitter and reload authorised snapshots. Reconcile the last sequence before accepting live updates.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/appcommunication-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
