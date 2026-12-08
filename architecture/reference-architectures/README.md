# Reference architectures

An Azure technology platform reference architecture (RA) describes a reusable
platform capability for platform architects: technology services and
infrastructure building blocks, interfaces, topology, flows,
requirements, trade-offs and operating boundaries. Business, application and
data concerns provide context and dependencies, not full designs. Use the
[reference architecture template](../../template/reference-architecture-template.md).

An RA explains how the platform works. What each resource must have is in the
[resource standards](../standards/README.md). Why a debatable choice was made
is in the [decision records](../standards/decisions/README.md).

The platform RA selects [service patterns](../patterns/README.md) for its
requirements; those patterns describe reusable service-level components and
their constraints. Deployment composes verified components through an
appropriate existing entrypoint, subject to guardrails and operational
validation. A workload composition is separate: workload teams select and
use platform capabilities and patterns, and own their application-specific
flows, integration and validation. Neither a platform design nor a pattern
alone proves deployment or production readiness.

Organise platform designs under the matching domain directory. These
categories follow the domains in
[`../resource-coverage.yaml`](../resource-coverage.yaml).

| Domain | Scope |
| --- | --- |
| [AI](./ai/) | Managed AI services |
| [Compute](./compute/) | Virtual machines and related compute |
| [Containers](./containers/) | Container registries and image promotion |
| [Data](./data/) | Data storage and protection |
| [Governance](./governance/) | Policy and resource governance |
| [Integration](./integration/) | Messaging and application integration |
| [Management](./management/) | Monitoring and operational management |
| [Networking](./networking/) | Network topology, connectivity and private service access |
| [Security](./security/) | Security services and cross-domain security architecture |

## Older workload-oriented designs

These existing documents are older workload-oriented designs, not platform RAs.
They have not been migrated to the platform reference design:

- [Private registry and controlled image release](containers/private-acr-image-release.md)
- [Azure landing zone with hub-and-spoke networking](networking/hub-spoke-landing-zone.md)

For cross-domain Terraform compositions, use
`infra/terraform/environments/reference-landing-zone/` when its entrypoint is
available and verified for the intended composition.
