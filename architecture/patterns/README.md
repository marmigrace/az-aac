# Reusable service patterns

Choose a service design, check its dependencies and find the matching runbook and Terraform examples.

**Read the recovery and replacement risks before using an example.** A component test proves only the operations in its evidence record.
The workload owner still needs to verify access, integration and recovery for the intended environment.

## Select and use a pattern

1. Use the [selection guides](../tech-select-guide/README.md) and [technology pattern catalogue](../pattern-catalogue.md) to compare designs and exclusions.
2. Check the [reference architecture](../reference-architectures/README.md) for shared dependencies. Identify who owns permissions, network paths, data protection and costs.
3. Trace each [resource requirement](../standards/README.md) to a setting, a test or an operator check. Include the standards for supporting resources.
4. Read the [runbook](../runbooks/README.md) and inspect the [module and example](../../infra/terraform/modules/README.md) where available. Check the planned resources against the agreed scope.
5. Record platform decisions in the reference architecture. Workload owners test their own consumer flows and restore procedures.

## Domains

Each domain links its designs to operating procedures. A design-only entry has no standalone deployment root.
Run component examples separately. They prepare part of a design, such as a volume group on an existing storage area network.

| Domain | Start here to choose |
| --- | --- |
| [Networking](networking/README.md) | Network topology, traffic inspection, name resolution, private access and routing |
| [Compute](compute/README.md) | Virtual machines, applications, functions, batch processing, images and desktop hosts |
| [Containers](containers/README.md) | Image distribution, container jobs and cluster hosting |
| [Data](data/README.md) | Storage, databases, migration, analytics and protection |
| [Integration](integration/README.md) | API management, application settings, messaging, events and workflows |
| [AI](ai/README.md) | Managed projects, search, document processing and model access |
| [Security](security/README.md) | Identity, workload permissions, key management and alert routing |
| [Management](management/README.md) | Telemetry, backup, recovery, automation and controlled changes |
| [Governance](governance/README.md) | Resource hierarchy, policy scope and cost oversight |

## Maturity and evidence

Read the `maturity` field on each pattern and the scope of any [Azure test evidence](../../infra/tests/azure/README.md).
No pattern currently claims end-to-end verification. Check [guardrail coverage](../standards/all-resources/coverage.yaml) separately.

| Level | What to check |
| --- | --- |
| `guidance` | Review the design, source status and outstanding decisions. There may be an offline example. |
| `buildable` | Check the Terraform root, automated controls and linked tests or runbooks. Confirm which settings the controls cover. |
| `verified` | Read the dated Azure evidence and confirm the tested configuration matches the proposed use. |

## Contributing

Follow the [pattern template](../../template/pattern-template.md), update the [catalogue register](../pattern-catalogue.yaml) and regenerate the catalogue.
Keep [service modules](../../infra/terraform/modules/README.md) independent. Compose across domains in the [reference landing zone](../../infra/terraform/environments/reference-landing-zone/README.md).
Record external dependencies and missing controls explicitly.

The `scripts/check_pattern_standards.py` check identifies missing or changed requirements. Reviewers must still verify each inheritance decision.
Trace applicable requirements to Checkov, Open Policy Agent tests and Azure Policy where those controls exist.
Coordinate changes with their owners. See [how standards and patterns fit together](../../START-HERE.md#how-standards-and-patterns-fit-together).
