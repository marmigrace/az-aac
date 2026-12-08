---
type: reference-architecture
maturity: guidance
outline: true
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure VM Image Builder platform reference architecture

## Status, scope and contract

Outline design 0.1, not a full reference design; 2026-12-08; compute domain
with identity, network, security and management dependencies. Owner and review
are unverified. It covers a shared image build and publishing capability. It is
not the hardening baseline itself, nor a patching service for running machines.

[VM Image Builder](https://learn.microsoft.com/azure/virtual-machines/image-builder-overview)
is a managed service, built on HashiCorp Packer, that builds Windows or Linux
images from a Marketplace or custom source and distributes them to Azure
Compute Gallery, managed images or VHDs. The platform team is recommended to
own templates, build identity, network and gallery; consumers own application
layers, testing and rollout of images to
[virtual machines](azure-virtual-machine-platform.md) or
[scale sets](azure-virtual-machine-scale-sets-platform.md). Region, naming, tag
values, targets, approvals and risk acceptance are inputs from the adopting
organisation.

## Topology, flows and decisions

**Diagram placeholder:** pipeline, image template, staging resource group,
build container, build VM, artefact storage, gallery and consumers. No figure
exists.

The service creates a staging resource group in your subscription. Each build
runs a container instance that drives a temporary build VM on a separate
subnet. Build resources are deleted afterwards, but the staging resource group
and storage account remain until the template is deleted.

| ID | Recommended choice and trade-off; no decision accepted |
| --- | --- |
| IB-D1 | Use a user-assigned identity limited to the image, storage and network actions it needs. A separate identity on the build VM can fetch secrets without giving the service direct access. |
| IB-D2 | Bring both the build VM and container instance subnets. Microsoft [recommends this topology](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-networking) for most scenarios; delegate the container instance subnet to `Microsoft.ContainerInstance/containerGroups`, keep the network in the service region, and operate egress and rules. |
| IB-D3 | Reach firewalled artefact storage by allowing the delegated container instance subnet. IP allow-listing of service addresses is not supported. |
| IB-D4 | Publish versioned images to Compute Gallery and keep template definitions in source control. The template resource is immutable and cannot be moved. |
| IB-D5 | Rebuild on a defined schedule from patched sources, test before release and define how consumers move off old versions. |

IB-T1: tampered scripts or artefacts enter every image; control write access,
pin sources and review changes. IB-T2: a secret or credential is left in the
image; scan before publishing. IB-T3: the build network or identity reaches
more than the build needs; test denied paths. No formal threat model or
residual-risk acceptance exists.

## WAF and operations

Reliability: keep earlier image versions and replicate to the regions that need
them. Security: IB-D1 to D3 and release testing. Cost Optimization: you pay for
build compute, storage and networking, and replication can add egress; delete
templates and old versions under an agreed retention rule. Azure Hybrid Benefit
for Windows Server is not supported by the service. Operational Excellence:
monitor build results and image age. Performance Efficiency: choose build VM
size for the customisation load and measure build time.

Source images marked TrustedLaunchSupported or ConfidentialVMSupported are
supported with constraints; TrustedLaunch and ConfidentialVM images are not
supported as sources. The distributed image keeps the source's Hyper-V
generation. The Azure DevOps task is in preview.

Onboard consumers with a supported image list and test deployment. Retire a
version only after checking what still uses it.

## Terraform and controls

An Azure Verified Module exists for VM image templates
([AVM index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/),
checked 2026-12-08). This repository implements no module, pattern or runnable
root for it, and the module's inputs have not been assessed.
[GR-001](../../guardrails/GR-001-network-isolation.md),
[GR-002](../../guardrails/GR-002-encryption-and-tls.md) and
[GR-003](../../guardrails/GR-003-mandatory-finops-tags.md)
apply to network paths, encryption and tags, including staging resources.
No Checkov, OPA or Azure Policy coverage for this service is evidenced.

## Sources and open items

Microsoft Learn pages linked above were opened and checked 2026-12-08; the AVM
index is not a Microsoft Learn page. The overview says a build without an
existing virtual network deploys a public IP, while the networking page, which
is written for Linux, says no public IP is deployed for direct connectivity.
Verify actual resources before relying on either (IB-OPEN-001). Region support,
quota, Windows networking behaviour and gallery replication limits are
**unverified**. IB-OPEN-002: engineering assesses the module, state boundary
and control coverage.

- [IB-SRC-001] — [VM Image Builder networking](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/image-builder-networking)
