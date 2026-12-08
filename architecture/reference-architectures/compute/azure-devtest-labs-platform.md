---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure DevTest Labs platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; compute domain
with identity, network and management dependencies. Owner and review are
unverified. It covers self-service development, test and training virtual
machines. It is not for production workloads.

[DevTest Labs](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-overview)
lets developers and testers create and manage Azure VMs in labs with
preconfigured bases, artefacts, templates and cost policies. The platform team
is recommended to own labs, policies, repositories and networking; lab users
own the contents of their VMs. Region, naming, tag values, targets, approvals
and risk acceptance are inputs from the adopting organisation.

## Service status and alternatives

Checked 2026-12-08: the overview page carries no retirement notice, and a
Microsoft Learn search found no retirement announcement for DevTest Labs. That
is not a commitment to future support; check again before adopting.

Related services are changing, so do not treat them as long-term replacements:

| Service | Status from Microsoft Learn |
| --- | --- |
| Azure Deployment Environments | [Retires 22 February 2027](https://learn.microsoft.com/azure/deployment-environments/deployment-environments-retirement-guide). |
| Azure Lab Services | [Retires 28 June 2027](https://learn.microsoft.com/azure/lab-services/retirement-guide). |
| Microsoft Dev Box | [Retires 18 September 2028](https://learn.microsoft.com/azure/dev-box/dev-box-retirement-guide); Windows 365 is the recommended path and is not a one-to-one replacement. |

Alternatives to compare: Windows 365 for persistent developer Cloud PCs;
[Azure Virtual Desktop](azure-virtual-desktop-platform.md) for pooled or
multi-session desktops; Bicep, ARM, Verified Modules or pipelines for
disposable environments; or plain [virtual machines](azure-virtual-machine-platform.md)
with policy and shutdown schedules. Fit and cost of each are **unverified**.

## Topology, flows and decisions

**Diagram placeholder:** lab owners, users, lab, VMs, artefact and template
repositories, network and cost reporting. No figure exists.

| ID | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| DL-D1 | Confirm DevTest Labs is still the best fit against the alternatives above and record an exit path. |
| DL-D2 | Set [allowed VM sizes and counts](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-overview), auto-shutdown and expiry. Tighter limits reduce cost and flexibility. |
| DL-D3 | Use private artefact and template repositories with reviewed changes, shared across labs. |
| DL-D4 | Prefer private IP addresses and an approved access path. VMs with public or shared IP addresses have [load balancer and public IP SKU considerations](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-standard-load-balancer). |
| DL-D5 | Treat lab VMs as disposable; keep source and data elsewhere. |

DL-T1: an unpatched or exposed lab VM becomes an entry point; test network
paths and assign patching. DL-T2: a malicious artefact runs on many VMs;
restrict repository writes. DL-T3: production data is copied into a lab; define
and check the data rule. No formal threat model or residual-risk acceptance
exists.

## WAF and operations

Reliability: rebuild from images and templates (DL-D5). Security: DL-D3 and D4.
Cost Optimization: use lab policies, schedules and cost tracking (DL-D2).
Operational Excellence: review inactive labs, expired VMs and artefacts.
Performance Efficiency: choose VM sizes from real build and test needs.

Onboard with an owner, cost allocation, allowed users and denied-access tests.
On offboarding, preserve needed work, then delete VMs and labs and check for
resources that remain.

## Terraform and controls

No usable Azure Verified Module exists for DevTest Labs: the
[AVM index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/)
lists it as not yet published (checked 2026-12-08). This repository implements
no module, pattern or runnable root.
[GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md)
apply to lab network paths, disks and tags. Tag inheritance to lab-created
resources and Checkov, OPA and Azure Policy coverage are unverified.

## Sources and open items

Microsoft Learn pages linked above were opened and checked 2026-12-08. The load
balancer page says Standard SKU support was in preview and that you must
configure a network security group to allow inbound traffic; whether it has
left preview is **unverified**. Lab network configuration, role model, identity
and backup are also **unverified**. DL-OPEN-001: platform owner decides whether to adopt
and sets a date to re-check status. DL-OPEN-002: network and security owners
verify access paths.
