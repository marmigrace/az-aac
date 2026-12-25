# Resource coverage

Generated from [architecture/resource-coverage.yaml](architecture/resource-coverage.yaml) by `python3 scripts/check_resource_coverage.py --write`. Do not edit by hand.

✓ present, ○ outline only, – none. Present does not mean complete, reviewed or approved. A `composition` is an existing deployment root and adds no module to the count. Each `component` counts as a module. Its `offline` example covers only that component. Charts count each resource once per layer, even if it has several modules. `partial` policy checks are listed in [guardrail coverage](architecture/standards/all-resources/coverage.yaml). Standard is the [resource standard](architecture/standards/README.md): what you must have and, where compared, what Microsoft also advises. Ownership and approval are the adopting organisation's, so they are not tracked here.

**74 resources:** 74 full, 0 outline and 0 missing reference architectures, 75 patterns, 61 Terraform modules and 1 composition(s) across 58 resources, 17 with policy checks, 74 resource standards, 74 runbooks, 28 tested in Azure.

19 of the 28 tested rows rest on a direct Terraform apply, re-plan and destroy only. They had no drift-repair, as-built, delete-lock or policy checks. The other 9 rows have a test kit run. Each row's evidence file says which it is.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/coverage/summary-dark.svg">
  <img src="assets/coverage/summary-light.svg" width="100%" alt="Bar chart of how many resources have each layer, and where the programme topics stand. The numbers are in the line above.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/coverage/by-domain-dark.svg">
  <img src="assets/coverage/by-domain-light.svg" width="100%" alt="Grid of domains against layers, showing how many resources in each domain have each layer.">
</picture>

Jump to: [Coverage gaps](#coverage-gaps) · [Guardrail checks](#guardrail-checks) · [Programme](#programme) · [Networking](#networking) · [Containers](#containers) · [Data](#data) · [Compute](#compute) · [Integration](#integration) · [AI](#ai) · [Security](#security) · [Management](#management) · [Governance](#governance)

## Coverage gaps

Only resources marked deployable are counted here. The programme is a subset. A resource can appear in several columns. A component counts as Terraform coverage and a partial check counts as a policy check. Some gaps reflect design choices.

| Scope | Resources | No pattern | No module or component | No policy checks | No runbook | No Azure test record |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All deployable resources | 58 | 0 | 0 | 41 | 0 | 30 |
| Deployable programme topics | 27 | 0 | 0 | 13 | 0 | 13 |

## Guardrail checks

Each row counts Terraform modules. Partial means the policy tests part of the requirement. The last column includes unassessed cases and gaps. An implementation does not establish live enforcement. Review the [evidence rules](architecture/standards/all-resources/verification.md) and the separate [AI profile](architecture/standards/all-resources/ai-profile.md).

| Guardrail | Partial | Implemented | No credited check |
| --- | ---: | ---: | ---: |
| GR-001 | 11 | 0 | 50 |
| GR-002 | 4 | 0 | 57 |
| GR-003 | 10 | 0 | 51 |
| GR-004 | 5 | 0 | 56 |
| GR-005 | 1 | 0 | 60 |
| GR-006 | 1 | 0 | 60 |
| GR-007 | 1 | 0 | 60 |
| GR-008 | 1 | 0 | 60 |
| GR-009 | 1 | 0 | 60 |
| GR-010 | 1 | 0 | 60 |
| GR-011 | 1 | 0 | 60 |
| GR-012 | 1 | 0 | 60 |

## Programme

The programme is the set of platform and technology topics agreed for delivery on 2026-12-08. They describe reusable platform capabilities, not complete workload solutions. Deliver them incrementally, starting with the ACR pilot. Priority is the delivery order the repository owner set where one exists, and a dash where none is set. A topic stays open until its architecture and applicable implementation, control, operational and validation evidence have been reviewed. Azure testing and deployment need separate authorisation. The Tested in Azure column records a past test. Check what changed since that run before relying on it.

**30 topics.**

| Priority | Topic | Domain | Deployable | Status |
| --- | --- | --- | :-: | --- |
| 1 | Hub-spoke platform | Networking | yes | tested in Azure 2026-12-11 |
| 2 | Container Registry | Containers | yes | tested in Azure 2026-12-11 |
| 3 | Event Hubs | Integration | yes | tested in Azure 2026-12-11 |
| 4 | Azure Monitor (incl. Application Insights) | Management | yes | tested in Azure 2026-12-15 |
| 5 | Identity and access (incl. managed identities) | Security | yes | tested in Azure 2026-12-11 |
| 6 | Secrets and keys (Key Vault) | Security | yes | tested in Azure 2026-12-11 |
| 7 | Blob Storage | Data | yes | built, not tested in Azure |
| 8 | Container Apps | Containers | yes | built, not tested in Azure |
| 9 | Kubernetes Service (AKS) | Containers | yes | tested in Azure 2026-12-11 |
| 10 | PostgreSQL | Data | yes | tested in Azure 2026-12-11 |
| 11 | Azure SQL (incl. Managed Instance) | Data | yes | tested in Azure 2026-12-15 |
| 12 | Service Bus | Integration | yes | tested in Azure 2026-12-15 |
| 13 | API Management | Integration | yes | built, not tested in Azure |
| 14 | Private connectivity (Private Link, DNS) | Networking | yes | tested in Azure 2026-12-15 |
| 15 | Network security and inspection (incl. NSG) | Networking | yes | supporting component only, no service proof |
| 16 | Azure Files | Data | yes | built, not tested in Azure |
| 17 | Backup | Management | yes | built, not tested in Azure |
| 18 | Site Recovery | Management | yes | built, not tested in Azure |
| 19 | Virtual Machines | Compute | yes | built, not tested in Azure |
| 20 | VM Scale Sets | Compute | yes | built, not tested in Azure |
| 21 | Container Instances | Containers | yes | tested in Azure 2026-12-15 |
| 22 | Hybrid connectivity (incl. ExpressRoute) | Networking | yes | built, not tested in Azure |
| 23 | Edge traffic management | Networking | yes | tested in Azure 2026-12-15 |
| 24 | Virtual Desktop | Compute | yes | built, not tested in Azure |
| 25 | Microsoft Foundry | AI | yes | built, not tested in Azure |
| 26 | AI Search | AI | yes | tested in Azure 2026-12-15 |
| 27 | AI gateway | AI | yes | built, not tested in Azure |
| – | Defender for Cloud | Security | no | pattern guidance, no dedicated module |
| – | Azure Policy | Governance | no | pattern guidance, no dedicated module |
| – | Cost Management | Governance | no | pattern guidance, no dedicated module |

## Networking

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Virtual Network (hub-spoke landing zone) | ✓ | 1 | ✓ | ✓ | partial | ✓ | 1 | ✓ | – | 2026-12-11 |
| Hub-spoke platform | ✓ | 1 | composition | ✓ | – | ✓ | – | ✓ | 2026-12-10 | 2026-12-11 |
| Network security and inspection (incl. NSG) | ✓ | 1 | 4 components | 4 offline | – | ✓ | – | ✓ | – | – |
| Private connectivity (Private Link, DNS) | ✓ | 1 | 2 components | 2 offline | – | ✓ | – | ✓ | – | 2026-12-15 |
| Hybrid connectivity (incl. ExpressRoute) | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Edge traffic management | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | 2026-12-15 |
| Regional traffic management | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | 2026-12-13 | 2026-12-15 |
| Bastion | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| NAT Gateway | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | 2026-12-15 |
| Virtual WAN | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| DDoS Protection | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |

## Containers

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Container Registry | ✓ | 1 | ✓ | ✓ | partial | ✓ | 1 | ✓ | – | 2026-12-11 |
| Kubernetes Service (AKS) | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | 2026-12-11 |
| Container Apps | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | – |
| Container Instances | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | 2026-12-15 |
| GitHub Container Registry | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |

## Data

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| PostgreSQL | ✓ | 1 | ✓ | ✓ | partial | ✓ | 1 | ✓ | – | 2026-12-11 |
| Azure SQL (incl. Managed Instance) | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | 2026-12-15 |
| SQL Server and Oracle on VMs | ✓ | 1 | component | offline | – | ✓ | – | ✓ | – | – |
| Oracle Database@Azure | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |
| Blob Storage | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | – |
| Azure Files | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| MySQL | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | 2026-12-08 | 2026-12-15 |
| Managed Redis | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | 2026-12-08 | 2026-12-15 |
| SQL Server enabled by Arc | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |
| Database Migration Service | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | 2026-12-15 |
| Data Lake Storage | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Data Explorer | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | 2026-12-08 | – |
| Databricks | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Fabric | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |
| Managed Disks | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | 2026-12-15 |
| Elastic SAN | ✓ | 1 | component | offline | – | ✓ | – | ✓ | – | – |
| Container Storage | ✓ | 1 | component | offline | – | ✓ | – | ✓ | – | – |
| NetApp Files | ✓ | 1 | component | offline | – | ✓ | – | ✓ | – | – |
| Managed Lustre | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |

## Compute

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| App Service | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Functions | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | 2026-12-15 |
| Virtual Machines | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | 2026-12-15 | – |
| VM Scale Sets | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | 2026-12-15 | – |
| Virtual Desktop | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Batch | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | 2026-12-15 |
| Arc-enabled servers | ✓ | 1 | – | – | – | ✓ | – | ✓ | 2026-12-15 | – |
| VM Image Builder | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | 2026-12-15 | – |
| DevTest Labs | ✓ | 1 | component | offline | – | ✓ | – | ✓ | – | 2026-12-15 |

## Integration

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Event Hubs | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | 2026-12-11 |
| Event Grid | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | 2026-12-15 |
| Service Bus | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | 2026-12-15 |
| API Management | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| API Center | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Application communication | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |
| Workflow and data movement (Logic Apps, Data Factory) | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |
| App Configuration | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | 2026-12-15 |
| Power Platform | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |

## AI

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Microsoft Foundry | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | – |
| AI Search | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | 2026-12-15 |
| AI gateway | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| AI services | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | – |

## Security

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Identity and access (incl. managed identities) | ✓ | 2 | ✓ | ✓ | partial | ✓ | – | ✓ | – | 2026-12-11 |
| Secrets and keys (Key Vault) | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | 2026-12-11 |
| Defender for Cloud | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |
| Entra External ID | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |

## Management

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Azure Monitor (incl. Application Insights) | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | 2026-12-10 | 2026-12-15 |
| Log Analytics workspace | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | 2026-12-25 |
| Backup | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | – |
| Site Recovery | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Network Watcher | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Automation | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | 2026-12-15 |
| Chaos Studio | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Portal dashboards | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |
| Database watcher (retiring) | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |
| ARM and Bicep deployment | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |

## Governance

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Azure Policy | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |
| Cost Management | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |
| Management groups and subscriptions | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |
