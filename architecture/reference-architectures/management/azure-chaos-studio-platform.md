---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Chaos Studio platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; management domain
with identity, governance and workload dependencies. Owner and review
unverified.

Use Chaos Studio to test how a workload behaves under injected faults and
outage scenarios. Faults act on real resources. This is a testing capability,
not a resilience design, and a completed run does not prove recovery.

The platform owner provides scoped workspaces, identities and guardrails.
Workload owners define the hypothesis, health signals, stop conditions and
recovery. Environments, test windows, approvals and risk acceptance are inputs
the adopting organisation supplies.

## Resource models

Microsoft's [model comparison](https://learn.microsoft.com/azure/chaos-studio/chaos-studio-workspaces-vs-experiments)
states that both are generally available:

- **Workspaces** is the current model. It discovers resources in a scope, runs
  Scenarios and produces a downloadable report for each run.
- **Experiments (classic)** is the legacy model being replaced. It receives no
  new features. Use it only for a fault or capability Workspaces lacks.

A Scenario may not test the same resources and faults as a classic experiment,
so Microsoft advises checking replacements in a pre-production environment.

The [Workspaces overview](https://learn.microsoft.com/azure/chaos-studio/chaos-studio-workspaces-overview)
states:

- A workspace scope is a subscription, resource group or service group.
- A system-assigned or user-assigned managed identity performs the actions.
  Its role assignments limit what a run can affect.
- A workspace can act on resources in any region.
- Reports record actions and outcomes. Pair them with your own health checks.

## Topology, flows and decisions

**Diagram placeholder:** operator, workspace, identity, target scope, workload
health signals and report store. No figure exists. Two permissions matter: who
can start a run, and what the workspace identity can reach.

| ID | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| CS-D1 | Use Workspaces for new tests; some faults may still need the classic model. |
| CS-D2 | Give each application or environment a narrow scope and least-privileged identity; more workspaces to manage. |
| CS-D3 | Start outside production; production tests need explicit approval, stop criteria and a recovery owner. |
| CS-D4 | Judge results against workload health signals, not run status; this needs monitoring before testing. |

CS-T1: a run affects more than intended (CS-D2). Platform and security review
discovered resources, exclusions and role assignments before each new scope.
CS-T2: unauthorised use disrupts a service. Security tests that unapproved
users cannot start runs. Formal threat model and risk acceptance are absent.

## WAF and operations

Reliability: test stated failure modes and record recovery (CS-D4). Security:
treat the workspace identity as privileged (CS-D2). Cost Optimization: service
pricing and the cost of test environments are unverified here. Operational
Excellence: agree windows, communications, stop and rollback steps and follow-up
actions. Performance Efficiency: observe latency and capacity during faults.

Onboard a workload only after its health signals and recovery steps exist. On
offboarding, remove workspaces, role assignments and identities.

## Terraform and controls

Azure Verified Modules lists no
[Terraform resource module](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/)
for Chaos Studio. This repository implements none. Provider support for
Workspaces and guardrail coverage are unverified.

## Sources and open items

CS-SRC-001: [Workspaces and Experiments (classic)](https://learn.microsoft.com/azure/chaos-studio/chaos-studio-workspaces-vs-experiments)
and CS-SRC-002: [Workspaces overview](https://learn.microsoft.com/azure/chaos-studio/chaos-studio-workspaces-overview),
opened and checked 2026-12-08. Supported resources, regions, limitations and
required roles are unverified. The module index is outside Microsoft Learn,
checked the same day.

- CS-OPEN-001: workload and risk owners agree which environments may be tested.
- CS-OPEN-002: engineering confirms deployment tooling and policy coverage.
