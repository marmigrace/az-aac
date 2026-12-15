# Terraform completion, issue 244

Point-in-time handover snapshot, 13 December 2026 (issue #244).

## Delivered candidate

Site Recovery now has a flat AzureRM 4.81.0 module and one-module example root.
It configures one regional fabric, two protection containers, policy, automatic Mobility updates and one protected VM.
Dependencies remain existing adopter-managed resources. No recovery operation or Azure deployment was performed.

Hub-spoke is registered as the existing reference-landing-zone composition. No duplicate module or kit change was introduced.
The coverage schema rejects a composition registered simultaneously as a module or supporting component.
Composition coverage adds no dedicated module or unrelated policy credit.

The branch contains 61 modules covering 57 deployable resources, plus one composition covering hub-spoke.
Of 58 deployable resources, 50 have dedicated modules, seven have components and one has a composition.
All 58 now have registered Terraform code. This is presence coverage. The seven component services remain incomplete.

## Validation

| Check | Result |
| --- | --- |
| Resource coverage and chart unit tests | PASS, 34 tests |
| Provider lock tests | PASS, one test and 25 subtests in the available snapshot |
| Site Recovery HCL parsing | PASS for both module and example |
| Terraform formatting for both new directories | PASS |
| Provider initialisation | PASS using the existing local provider installation |
| Native module test and module/example validation | BLOCKED before provider schema loading. The sandbox denied the provider's Unix listener with `bind: operation not permitted` |
| Native Terraform test cases | GitHub run 49062262907 passed all 22 module cases. The example fixture now checks planned resource wiring instead of a mock apply that generated invalid Azure IDs. Run 49063885192 passed the example and module. The new encryption tests need a further run |
| Full `python3 scripts/check.py` | Attempted. The reconstructed local snapshot lacks newer unrelated files and native provider execution is blocked. No full pass claimed |
| Independent technical review | An AI reviewer checked the module and runbook against the standard and rechecked the revised tests. This records a wording comparison only |
| Azure replication, failover, cleanup, reprotection and return | NOT RUN |

GitHub run 49063885192 passed the Terraform job, 1,500 repository tests and 501 subtests.
Traceability failed because the standard lacked module mappings and both review records were missing.
After independent technical review, the coordinator recorded the comparisons and reran traceability successfully.
No workflow changed. Deployment, source acceptance and risk decisions remain with the owners.

## Requirement boundaries

The module README maps ASR-STD-001/002/004/005/008/014 to exact configuration and remaining verification.
The standard links those six configuration checks to the module tests. The review also covers all 16 runbook requirements.
The added disk tests check the target encryption set for a customer-managed key and reject a missing mapping.
Key access, cache security and transport encryption still require separate evidence.

Terraform checks exact dependency IDs, one subscription and region, disk zones and types, NIC ownership, existing subnets and separate test-network placement.
Readiness references are declarations. They cannot authenticate approval or prove actual isolation, cache compatibility, complete VM inventory or backup recovery.
Cache soft delete, identity/firewall compatibility and exceptions remain explicit adopter prerequisites.
No service-specific Checkov, OPA or Azure Policy credit was added. All 12 platform guardrail gaps are registered for the new module.

## Remaining completion scope

| Resource | Remaining Terraform work |
| --- | --- |
| Network security and inspection | Compose inspection and routing with the existing firewall, policy, NSG and route components |
| Private connectivity | Integrate private endpoints, DNS zones, links and consumer networks |
| SQL Server and Oracle on VMs | Complete database hosting and Oracle provisioning against an agreed installation and licensing contract |
| Elastic SAN | Add SAN, volume and connectivity provisioning |
| Container Storage | Add pools and workload integration |
| NetApp Files | Add volumes, connectivity and selected data protection |
| DevTest Labs | Add labs, networks, policies and VM configuration |

The 16 excluded topics retain their classification. This change does not claim enterprise-scope automation or add live test evidence.

## Review and possible cuts

Self-review checked resource wiring, destructive lifecycle limits, dependency lookups, tests, coverage counting and documentation claims.
No cut is proposed. The repeated typed input contract in the example provides root validation and makes every required adopter input visible.
Removing it would weaken that contract. No unrelated files were deleted or changed.

## Workspace interruption

The local workspace disconnected before the networking batch was published. Its approved issue is #246.
Repository fixes above were prepared through GitHub after the connection dropped.
The catalogue renderer was reproduced from the existing generator and checked byte for byte against the unchanged generated page before producing the updated page.
The Python generator and complete validation must verify the result on the next GitHub run.
