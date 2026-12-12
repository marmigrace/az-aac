# Resource coverage

Generated from [architecture/resource-coverage.yaml](architecture/resource-coverage.yaml) by `python scripts/check_resource_coverage.py --write`. Do not edit by hand.

✓ present, ○ outline only, – none. Present does not mean complete, reviewed or approved. Each `component` counts as a module. Its `offline` example covers only that component. Charts count each resource once per layer, even if it has several modules. `partial` policy checks are listed in [guardrail coverage](architecture/standards/all-resources/coverage.yaml). Standard is the [resource standard](architecture/standards/README.md): what you must have and, where compared, what Microsoft also advises. Ownership and approval are the adopting organisation's, so they are not tracked here.

**74 resources:** 74 full, 0 outline and 0 missing reference architectures, 30 patterns, 31 Terraform modules across 27 resources, 12 with policy checks, 74 resource standards, 25 runbooks, 9 tested in Azure.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/coverage/summary-dark.svg">
  <img src="assets/coverage/summary-light.svg" width="100%" alt="Bar chart of how many resources have each layer, and where the programme topics stand. The numbers are in the line above.">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/coverage/by-domain-dark.svg">
  <img src="assets/coverage/by-domain-light.svg" width="100%" alt="Grid of domains against layers, showing how many resources in each domain have each layer.">
</picture>

Jump to: [Coverage gaps](#coverage-gaps) · [Programme](#programme) · [Networking](#networking) · [Containers](#containers) · [Data](#data) · [Compute](#compute) · [Integration](#integration) · [AI](#ai) · [Security](#security) · [Management](#management) · [Governance](#governance)

## Coverage gaps

Only resources marked deployable are counted here. The programme is a subset. A resource can appear in several columns. A component counts as Terraform coverage and a partial check counts as a policy check. Some gaps reflect design choices.

| Scope | Resources | No pattern | No module or component | No policy checks | No runbook | No Azure test record |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| All deployable resources | 58 | 28 | 31 | 46 | 33 | 49 |
| Deployable programme topics | 27 | 0 | 2 | 17 | 4 | 20 |

### Deployable resources without a pattern

| Domain | Count | Resources |
| --- | ---: | --- |
| [AI](#ai) | 1 | AI services |
| [Compute](#compute) | 5 | App Service, Functions, Batch, VM Image Builder, DevTest Labs |
| [Data](#data) | 12 | SQL Server and Oracle on VMs, MySQL, Managed Redis, Database Migration Service, Data Lake Storage, Data Explorer, Databricks, Managed Disks, Elastic SAN, Container Storage, NetApp Files, Managed Lustre |
| [Integration](#integration) | 2 | API Center, App Configuration |
| [Management](#management) | 3 | Network Watcher, Automation, Chaos Studio |
| [Networking](#networking) | 5 | Regional traffic management, Bastion, NAT Gateway, Virtual WAN, DDoS Protection |

### Patterns without a registered module or component

Hub-spoke platform, Event Grid, Site Recovery.

### Patterns without a registered runbook

Network security and inspection (incl. NSG), Private connectivity (Private Link, DNS), Blob Storage, Event Grid, Service Bus.

## Programme

The programme is the set of platform and technology topics agreed for delivery on 2026-12-08. They describe reusable platform capabilities, not complete workload solutions. Deliver them incrementally, starting with the ACR pilot. Priority is the delivery order the repository owner set where one exists, and a dash where none is set. A topic stays open until its architecture and applicable implementation, control, operational and validation evidence have been reviewed. Azure testing and deployment need separate authorisation. The Tested in Azure column records a past test. Check what changed since that run before relying on it.

**30 topics.**

| Priority | Topic | Domain | Deployable | Status |
| --- | --- | --- | :-: | --- |
| 1 | Hub-spoke platform | Networking | yes | tested in Azure 2026-12-11 |
| 2 | Container Registry | Containers | yes | tested in Azure 2026-12-11 |
| 3 | Event Hubs | Integration | yes | tested in Azure 2026-12-11 |
| 4 | Azure Monitor (incl. Application Insights) | Management | yes | built, not tested in Azure |
| 5 | Identity and access (incl. managed identities) | Security | yes | tested in Azure 2026-12-11 |
| 6 | Secrets and keys (Key Vault) | Security | yes | tested in Azure 2026-12-11 |
| 7 | Blob Storage | Data | yes | built, not tested in Azure |
| 8 | Container Apps | Containers | yes | built, not tested in Azure |
| 9 | Kubernetes Service (AKS) | Containers | yes | tested in Azure 2026-12-11 |
| 10 | PostgreSQL | Data | yes | tested in Azure 2026-12-11 |
| 11 | Azure SQL (incl. Managed Instance) | Data | yes | built, not tested in Azure |
| 12 | Service Bus | Integration | yes | built, not tested in Azure |
| 13 | API Management | Integration | yes | built, not tested in Azure |
| – | Network security and inspection (incl. NSG) | Networking | yes | supporting component only, no service proof |
| – | Private connectivity (Private Link, DNS) | Networking | yes | supporting component only, no service proof |
| – | Hybrid connectivity (incl. ExpressRoute) | Networking | yes | built, not tested in Azure |
| – | Edge traffic management | Networking | yes | built, not tested in Azure |
| – | Container Instances | Containers | yes | built, not tested in Azure |
| – | Azure Files | Data | yes | built, not tested in Azure |
| – | Virtual Machines | Compute | yes | built, not tested in Azure |
| – | VM Scale Sets | Compute | yes | built, not tested in Azure |
| – | Virtual Desktop | Compute | yes | built, not tested in Azure |
| – | Microsoft Foundry | AI | yes | built, not tested in Azure |
| – | AI Search | AI | yes | built, not tested in Azure |
| – | AI gateway | AI | yes | built, not tested in Azure |
| – | Defender for Cloud | Security | no | reference architecture only |
| – | Backup | Management | yes | built, not tested in Azure |
| – | Site Recovery | Management | yes | pattern guidance, no dedicated module |
| – | Azure Policy | Governance | no | reference architecture only |
| – | Cost Management | Governance | no | reference architecture only |

## Networking

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Virtual Network (hub-spoke landing zone) | ✓ | 1 | ✓ | ✓ | partial | ✓ | 1 | ✓ | – | 2026-12-11 |
| Hub-spoke platform | ✓ | 1 | – | – | – | ✓ | – | ✓ | 2026-12-10 | 2026-12-11 |
| Network security and inspection (incl. NSG) | ✓ | 1 | 4 components | 4 offline | – | ✓ | – | – | – | – |
| Private connectivity (Private Link, DNS) | ✓ | 1 | 2 components | 2 offline | – | ✓ | – | – | – | – |
| Hybrid connectivity (incl. ExpressRoute) | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Edge traffic management | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Regional traffic management | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Bastion | ✓ | – | – | – | – | ✓ | – | – | – | – |
| NAT Gateway | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Virtual WAN | ✓ | – | – | – | – | ✓ | – | – | – | – |
| DDoS Protection | ✓ | – | – | – | – | ✓ | – | – | – | – |

## Containers

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Container Registry | ✓ | 1 | ✓ | ✓ | partial | ✓ | 1 | ✓ | – | 2026-12-11 |
| Kubernetes Service (AKS) | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | 2026-12-11 |
| Container Apps | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Container Instances | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| GitHub Container Registry | ✓ | – | – | – | – | ✓ | – | – | – | – |

## Data

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| PostgreSQL | ✓ | 1 | ✓ | ✓ | partial | ✓ | 1 | ✓ | – | 2026-12-11 |
| Azure SQL (incl. Managed Instance) | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| SQL Server and Oracle on VMs | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Oracle Database@Azure | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Blob Storage | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | – | – | – |
| Azure Files | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| MySQL | ✓ | – | – | – | – | ✓ | – | – | 2026-12-08 | – |
| Managed Redis | ✓ | – | – | – | – | ✓ | – | – | 2026-12-08 | – |
| SQL Server enabled by Arc | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Database Migration Service | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Data Lake Storage | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Data Explorer | ✓ | – | – | – | – | ✓ | – | – | 2026-12-08 | – |
| Databricks | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Fabric | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Managed Disks | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Elastic SAN | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Container Storage | ✓ | – | – | – | – | ✓ | – | – | – | – |
| NetApp Files | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Managed Lustre | ✓ | – | – | – | – | ✓ | – | – | – | – |

## Compute

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| App Service | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Functions | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Virtual Machines | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| VM Scale Sets | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Virtual Desktop | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Batch | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Arc-enabled servers | ✓ | – | – | – | – | ✓ | – | – | – | – |
| VM Image Builder | ✓ | – | – | – | – | ✓ | – | – | – | – |
| DevTest Labs | ✓ | – | – | – | – | ✓ | – | – | – | – |

## Integration

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Event Hubs | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | 2026-12-11 |
| Event Grid | ✓ | 1 | – | – | – | ✓ | – | – | – | – |
| Service Bus | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | – | – | – |
| API Management | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| API Center | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Application communication | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Workflow and data movement (Logic Apps, Data Factory) | ✓ | – | – | – | – | ✓ | – | – | – | – |
| App Configuration | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Power Platform | ✓ | – | – | – | – | ✓ | – | – | – | – |

## AI

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Microsoft Foundry | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | – |
| AI Search | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | – |
| AI gateway | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| AI services | ✓ | – | – | – | – | ✓ | – | – | – | – |

## Security

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Identity and access (incl. managed identities) | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | 2026-12-11 |
| Secrets and keys (Key Vault) | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | 2026-12-11 |
| Defender for Cloud | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Entra External ID | ✓ | – | – | – | – | ✓ | – | – | – | – |

## Management

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Azure Monitor (incl. Application Insights) | ✓ | 1 | ✓ | – | – | ✓ | – | ✓ | 2026-12-10 | – |
| Log Analytics workspace | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | ✓ | – | 2026-12-11 |
| Backup | ✓ | 1 | ✓ | ✓ | – | ✓ | – | ✓ | – | – |
| Site Recovery | ✓ | 1 | – | – | – | ✓ | – | ✓ | – | – |
| Network Watcher | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Automation | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Chaos Studio | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Portal dashboards | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Database watcher (retiring) | ✓ | – | – | – | – | ✓ | – | – | – | – |
| ARM and Bicep deployment | ✓ | – | – | – | – | ✓ | – | – | – | – |

## Governance

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Standard | ADRs | Runbook | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Azure Policy | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Cost Management | ✓ | – | – | – | – | ✓ | – | – | – | – |
| Management groups and subscriptions | ✓ | – | – | – | – | ✓ | – | – | – | – |
