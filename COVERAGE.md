# Resource coverage

Generated from [architecture/resource-coverage.yaml](architecture/resource-coverage.yaml) by `python scripts/check_resource_coverage.py --write`. Do not edit by hand.

✓ present, ○ outline only, – none. Present does not mean complete, reviewed or approved. `partial` policy checks are listed in [guardrail coverage](architecture/guardrails/coverage.yaml). Recommendations is the Microsoft service guide and Well-Architected mapping. Ownership and approval are the adopting organisation's, so they are not tracked here.

**73 resources:** 65 full, 8 outline and 0 missing reference architectures, 8 patterns, 6 Terraform modules, 5 with policy checks, 6 recommendation tables, 5 runbooks, 0 tested in Azure.

## Networking

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Virtual Network (hub-spoke landing zone) | ✓ | 1 | ✓ | ✓ | partial | ✓ | ✓ | 1 | ✓ | – | – | – |
| Hub-spoke platform | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Network security and inspection (incl. NSG) | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Private connectivity (Private Link, DNS) | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Hybrid connectivity (incl. ExpressRoute) | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Edge traffic management | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Regional traffic management | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Bastion | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| NAT Gateway | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Virtual WAN | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| DDoS Protection | ✓ | – | – | – | – | – | – | – | – | – | – | – |

## Containers

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Container Registry | ✓ | 1 | ✓ | ✓ | partial | ✓ | ✓ | 1 | ✓ | ✓ | – | – |
| Kubernetes Service (AKS) | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | – | – | – | – | – |
| Container Apps | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Container Instances | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| GitHub Container Registry | ✓ | – | – | – | – | – | – | – | – | – | – | – |

## Data

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| PostgreSQL | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | 1 | ✓ | – | – | – |
| Azure SQL (incl. Managed Instance) | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| SQL Server and Oracle on VMs | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Oracle Database@Azure | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Blob Storage | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Azure Files | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| MySQL | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Managed Redis | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| SQL Server enabled by Arc | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Database Migration Service | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Data Lake Storage | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Data Explorer | ✓ | – | – | – | – | – | – | – | – | – | 2026-12-08 | – |
| Databricks | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Fabric | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Managed Disks | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Elastic SAN | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Container Storage | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| NetApp Files | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Managed Lustre | ✓ | – | – | – | – | – | – | – | – | – | – | – |

## Compute

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| App Service | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Functions | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Virtual Machines | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| VM Scale Sets | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Virtual Desktop | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Batch | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Arc-enabled servers | ○ | – | – | – | – | – | – | – | – | – | – | – |
| VM Image Builder | ○ | – | – | – | – | – | – | – | – | – | – | – |
| DevTest Labs | ○ | – | – | – | – | – | – | – | – | – | – | – |

## Integration

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Event Hubs | ✓ | 1 | ✓ | ✓ | partial | ✓ | – | – | ✓ | – | – | – |
| Event Grid | ✓ | 1 | – | – | – | – | – | – | – | – | – | – |
| Service Bus | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| API Management | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| API Center | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Application communication | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Workflow and data movement (Logic Apps, Data Factory) | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| App Configuration | ○ | – | – | – | – | – | – | – | – | – | – | – |
| Power Platform | ○ | – | – | – | – | – | – | – | – | – | – | – |

## AI

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Microsoft Foundry | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| AI Search | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| AI gateway | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| AI services | ○ | – | – | – | – | – | – | – | – | – | – | – |

## Security

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Identity and access (incl. managed identities) | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Secrets and keys (Key Vault) | ✓ | 1 | ✓ | ✓ | – | ✓ | ✓ | – | ✓ | – | – | – |
| Defender for Cloud | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Entra External ID | ○ | – | – | – | – | – | – | – | – | – | – | – |

## Management

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Azure Monitor (incl. Application Insights) | ✓ | 1 | – | – | – | – | – | – | – | – | – | – |
| Backup | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Site Recovery | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Network Watcher | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Automation | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Chaos Studio | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Portal dashboards | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Database watcher (retiring) | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| ARM and Bicep deployment | ✓ | – | – | – | – | – | – | – | – | – | – | – |

## Governance

| Resource | RA | Patterns | Terraform | Deploy root | Policy checks | Recommendations | Requirements | ADRs | Runbook | Service guide | Sources checked | Tested in Azure |
| --- | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: | :-: |
| Azure Policy | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Cost Management | ✓ | – | – | – | – | – | – | – | – | – | – | – |
| Management groups and subscriptions | ○ | – | – | – | – | – | – | – | – | – | – | – |
