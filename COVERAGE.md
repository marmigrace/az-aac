# Resource coverage

Generated from [architecture/resource-coverage.yaml](architecture/resource-coverage.yaml) by `python scripts/check_resource_coverage.py --write`. Do not edit by hand.

✓ present, ○ outline only, – none. Present does not mean complete, reviewed or approved. `partial` policy checks are listed in [guardrail coverage](architecture/guardrails/coverage.yaml). Recommendations is the Microsoft service guide and Well-Architected mapping. Ownership and approval are the adopting organisation's, so they are not tracked here.

**73 resources:** 58 full, 15 outline and 0 missing reference architectures, 8 patterns, 6 Terraform modules, 5 with policy checks, 6 recommendation tables, 5 runbooks, 0 tested in Azure.

## Networking

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Virtual Network (hub-spoke landing zone) | ✓ | 1 | ✓ | ✓ | partial | ✓ | ✓ | 1 | ✓ | – | 2026-12-08 | – |
| Hub-spoke platform | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Network security and inspection (incl. NSG) | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Private connectivity (Private Link, DNS) | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Hybrid connectivity (incl. ExpressRoute) | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Edge traffic management | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Regional traffic management | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Bastion | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| NAT Gateway | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Virtual WAN | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| DDoS Protection | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |

## Containers

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Container Registry | ✓ | 1 | ✓ | ✓ | partial | ✓ | ✓ | 1 | ✓ | ✓ | 2026-12-08 | – |
| Kubernetes Service (AKS) | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | – | – | – | 2026-12-08 | – |
| Container Apps | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Container Instances | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| GitHub Container Registry | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |

## Data

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| PostgreSQL | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | 1 | ✓ | – | 2026-12-08 | – |
| Azure SQL (incl. Managed Instance) | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| SQL Server and Oracle on VMs | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Oracle Database@Azure | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Blob Storage | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Azure Files | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| MySQL | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Managed Redis | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| SQL Server enabled by Arc | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Database Migration Service | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Data Lake Storage | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Data Explorer | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Databricks | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Fabric | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Managed Disks | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Elastic SAN | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Container Storage | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| NetApp Files | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Managed Lustre | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |

## Compute

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| App Service | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Functions | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Virtual Machines | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| VM Scale Sets | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Virtual Desktop | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Batch | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Arc-enabled servers | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| VM Image Builder | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| DevTest Labs | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |

## Integration

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Event Hubs | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | – | ✓ | – | 2026-12-08 | – |
| Event Grid | ✓ | 1 | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Service Bus | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| API Management | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| API Center | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Application communication | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Workflow and data movement (Logic Apps, Data Factory) | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| App Configuration | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Power Platform | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |

## AI

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Microsoft Foundry | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| AI Search | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| AI gateway | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| AI services | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |

## Security

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Identity and access (incl. managed identities) | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Secrets and keys (Key Vault) | ✓ | 1 | ✓ | ✓ | – | ✓ | ✓ | – | ✓ | – | 2026-12-08 | – |
| Defender for Cloud | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Entra External ID | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |

## Management

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Azure Monitor (incl. Application Insights) | ✓ | 1 | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Backup | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Site Recovery | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Network Watcher | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Automation | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Chaos Studio | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Portal dashboards | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Database watcher (retiring) | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| ARM and Bicep deployment | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |

## Governance

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Azure Policy | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Cost Management | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Management groups and subscriptions | ○ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
