# Well-Architected Framework mapping

[acr.yaml](acr.yaml) and [vnet.yaml](vnet.yaml) map each requirement in the
[requirement registers](../requirements/README.md) to Azure Well-Architected
Framework checklist codes.

**The mapping is repository judgement, not a Microsoft assessment.** A mapped
code does not mean the checklist recommendation is met, or that the requirement
is implemented or tested. No tooling checks these files.

## Method

1. Read the five design review checklists on Microsoft Learn on 2026-12-08:
   [Reliability](https://learn.microsoft.com/en-us/azure/well-architected/reliability/checklist),
   [Security](https://learn.microsoft.com/en-us/azure/well-architected/security/checklist),
   [Cost Optimisation](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/checklist),
   [Operational Excellence](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/checklist) and
   [Performance Efficiency](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/checklist).
2. Map each requirement statement to the codes whose recommendation it
   addresses, wholly or in part. A `note` explains less obvious or weak links.
3. Use an empty list with a reason where no code fits. At present every
   requirement has at least one code.

Code links come from the checklist tables. The individual recommendation pages
were not reviewed.

## Codes with no requirement

Counted across both registers. A listed code is a prompt to consider, not proof
of a defect: the checklists are written for workloads, and these registers cover
two platform services.

| Pillar | Codes mapped | Codes with no requirement |
| --- | --- | --- |
| Reliability | 4 of 10 | RE:01, RE:03, RE:05, RE:06, RE:07, RE:08 |
| Security | 9 of 12 | SE:09, SE:10, SE:12 |
| Cost Optimisation | 3 of 14 | CO:01, CO:04, CO:05, CO:06, CO:07, CO:08, CO:09, CO:11, CO:12, CO:13, CO:14 |
| Operational Excellence | 6 of 11 | OE:01, OE:03, OE:08, OE:09, OE:10 |
| Performance Efficiency | 3 of 12 | PE:04, PE:05, PE:06, PE:07, PE:08, PE:09, PE:10, PE:11, PE:12 |

## Service guides

- Virtual Network:
  [Architecture best practices for Azure Virtual Network](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/virtual-network).
- Container Registry: the
  [service guide catalogue](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/)
  listed no guide on 2026-12-08. The product page
  [Secure your Azure Container Registry deployment](https://learn.microsoft.com/en-us/azure/container-registry/secure-container-registry)
  is related guidance, not a Well-Architected service guide.

This mapping does not compare the requirements with the service guide
recommendations.
