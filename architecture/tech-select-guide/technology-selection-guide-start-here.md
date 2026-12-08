---
type: selection-guide
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Technology selection guides

## Purpose

These guides help architects and engineers compare technology options for a
workload. Use them to frame the need, identify candidate technologies, verify
product capabilities, and record a reasoned selection. A guide supports
technology selection; it does not replace workload-specific architecture,
security, reliability, operations, or cost assessment.

## Selection workflow

1. Define the workload outcome, constraints, data and integration needs, and
   security, reliability, performance, operational, and cost requirements.
2. Find the relevant capability in the
   [Azure domain register](../capabilities/azure-domain-register.yaml).
3. Compare options using the relevant guide. Treat a suggested option as a
   candidate, not an approval or guarantee of availability.
4. Verify material product capabilities and limitations against primary
   Microsoft Learn documentation. Use provider documentation for non-Microsoft
   services.
5. Check relevant reference architectures and patterns when available. Record
   design gaps rather than treating a selection guide as detailed design.
6. Record the workload need, selected option, alternatives, constraints,
   verified product facts, dependencies, exceptions, and rationale in the
   workload's architecture record.
7. Revisit the selection if requirements or service availability change. If no
   listed option fits, document the gap and seek architecture review before
   adopting an unlisted technology.

## Handling uncertainty

- Mark unverified availability, ownership, or lifecycle status as requiring
  confirmation; do not infer approval.
- Record conflicting guidance and source locations, then request
  reconciliation.
- Keep reference architecture gaps visible and confirm unresolved design
  decisions through the applicable architecture review.
- Record exceptions with their rationale, accountable role, and review date.

## What to record

- Workload need and capability.
- Selected technology and alternatives considered.
- Product constraints verified against authoritative documentation.
- Availability and lifecycle status that still require confirmation.
- Reference architecture or pattern used, and any design gaps.
- Security, identity, network, resilience, performance, operations, cost, and
  dependency needs.
- Exceptions, unresolved decisions, and evidence required.

## Guide library

- [Analytics](./technology-selection-guide-analytics.md)
- [Application communication](./technology-selection-guide-app-communication.md)
- [Compute](./technology-selection-guide-compute.md)
- [Container registry](./technology-selection-guide-container-registry.md)
- [Databases](./technology-selection-guide-databases.md)
- [Integration](./technology-selection-guide-integration.md)
- [Networking](./technology-selection-guide-networking.md)
- [Storage](./technology-selection-guide-storage.md)
- [Guide template](./technology-selection-guide-template.md)

The [selection workflow](../../docs/diagrams/technology-selection-guide-workflow.drawio.svg) is
provided as an editable Draw.io SVG.
