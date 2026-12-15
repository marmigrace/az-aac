---
type: reference-architecture
maturity: guidance
sources_checked: 2026-12-15
review_by: 2027-06-08
---

# Azure VM Image Builder platform reference architecture

This design is for a platform team that builds virtual machine (VM) images for
several teams. Azure VM Image Builder builds the images and Azure Compute Gallery
publishes them. It is guidance only. A candidate-template profile exists, but no tested image build
exists in this repository.

1. Check [whether it suits you](#applicability-and-boundaries).
2. Read the [warnings](#warnings-before-adoption).
3. Supply the [decisions and inputs](#decisions-and-inputs-to-supply).
4. Follow [getting started](#getting-started).

## Document information

| Field | Value |
| --- | --- |
| Status and version | Design, 0.4 |
| Domain | Compute. Depends on identity, networking, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | 2026-12-15, source claims checked. No independent evidence-verifier review |

## Business need and platform outcome

Use a shared image build and publishing capability where several teams need
consistent, rebuildable VM images. This is a recommendation. VM Image Builder is
a managed service built on HashiCorp Packer
([overview](https://learn.microsoft.com/azure/virtual-machines/image-builder-overview)). It starts from Windows or Linux images, from Azure
Marketplace or existing custom images. It distributes the result to Azure Compute
Gallery, managed images or virtual hard disks (VHDs).

The business need is an input from the adopting organisation (IB-SRC-002). No
business case, baseline, funding or approval evidence has been supplied.

## Warnings before adoption

- **Deleting a template deletes things.** A VHD in the service-managed storage
  account is deleted with the image template ([reliability](https://learn.microsoft.com/azure/reliability/reliability-vm-image-builder)). Resources in
  the staging resource group, including build logs, are also deleted when the
  service has permission ([template reference](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json)). Microsoft advises
  [resource locks](https://learn.microsoft.com/azure/virtual-machines/image-builder-best-practices) to prevent accidental template deletion.
- **Replace templates, do not edit them.** The resource is immutable and cannot
  be moved ([overview](https://learn.microsoft.com/azure/virtual-machines/image-builder-overview)). Submitting over an existing template fails with
  "Update/Upgrade of image templates is currently not supported"
  ([troubleshooting](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-troubleshoot)). One documented exception: API version 2024-02-01
  added updates to `vmProfile` (build size, disk size, identities and subnets)
  ([release notes](https://learn.microsoft.com/azure/virtual-machines/image-builder-api-update-release-notes)).
- **Default Gen1 build size is retiring.** The default, `Standard_D1_v2`, is in
  the Dv2 series, which retires on 1 May 2028
  ([retirements](https://learn.microsoft.com/azure/virtual-machines/sizes/lifecycle/retirements-and-capacity-restrictions)). From July 2026, new subscriptions cannot deploy it and
  existing ones get no extra quota. The `Standard_D2_v2` that the
  [template reference](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json) suggests for Windows is in the same series. Set a
  current size (IB-D5).
- **Irreversible key choice.** After you encrypt gallery images with your own
  keys, you cannot return those images to platform-managed keys
  ([image encryption](https://learn.microsoft.com/azure/virtual-machines/image-version-encryption)). A version encrypted with a customer-managed key
  also cannot be the source for another image version.
- **VHD outputs.** Do not use them to provision new VMs. After the unmanaged disk
  retirement, the service can still create VHDs, but they cannot provision new
  VMs. The linked migration deadline was 31 March 2026
  ([release notes](https://learn.microsoft.com/azure/virtual-machines/image-builder-api-update-release-notes)). Confirm the current retirement date on the
  migration page that the notes link.
- **Gallery version deletion (effect unverified).** Treat deleting an image
  version as unrecoverable until verified (IB-OPEN-005). Also assume it can stop
  a scale set that references it from scaling out. Check consumer references
  first.

## Applicability and boundaries

Use this to build and publish generalised images. A generalised image has its
machine-specific details removed, for example by Sysprep on Windows.

**Not suitable when:**

- Your source image is specialised. Only generalised source images are supported
  ([template reference](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json)).
- Your source image has the `TrustedLaunch` or `ConfidentialVM` security type.
  `TrustedLaunchSupported` and `ConfidentialVMSupported` sources are supported
  ([overview](https://learn.microsoft.com/azure/virtual-machines/image-builder-overview)).
- You need VHDs to provision new VMs.
- The service is not offered in a region you can build in. Images can still be
  distributed to other regions ([overview](https://learn.microsoft.com/azure/virtual-machines/image-builder-overview)).
- You need an availability service-level agreement (SLA) or zone resilience for
  builds ([reliability](https://learn.microsoft.com/azure/reliability/reliability-vm-image-builder)).

The [compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md)
compares compute hosting. It does not compare image build tools.

This design is not the hardening baseline, a patching service for running
machines or a backup process. Consumers own application layers, testing and
rollout to [virtual machines](azure-virtual-machine-platform.md) or
[scale sets](azure-virtual-machine-scale-sets-platform.md). Region, naming, tag
values, targets, approvals and risk acceptance are inputs from the adopting
organisation. Shared identity, connectivity, source control, governance and
monitoring services are assumed. Their owners and readiness are unverified.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Consumers deploy versioned images from Compute Gallery. Supported image list to be decided. | Platform and consumer roles recommended. |
| Variants and prerequisites | Source image, operating system, generation, security type and target regions are a catalogue to agree. | Platform, security and consumer. Agreement unverified. |
| Expectations | Image refresh interval, build support hours, recovery and retention targets are unverified. | Service and business owners to agree. No service-level objective (SLO) evidence. |
| Responsibilities | Recommended: platform owns templates, build identity, network and gallery. Consumers own testing and rollout. | Responsibility agreement unverified. |

### Decisions and inputs to supply

| Input | Who decides (recommended) | Affects | Needed before |
| --- | --- | --- | --- |
| Region, naming and tag values | Adopting organisation | IB-D8 | Creating resources |
| Source images, operating systems, generation and security type | Platform, security and consumer | IB-D5 | Image definitions |
| Target regions, replica storage and recovery need | Service owner | IB-D7 | Image definitions and template |
| Rebuild schedule and maximum image age | Platform and consumer | IB-D5 | First scheduled build |
| Build timeout | Platform | IB-D8 | Template |
| Minimum number or age of versions kept for rollback | Platform and finance | IB-D8 | First retirement |
| Release gate pass criteria | Security and platform | IB-D10 | First release |
| Log retention and alert owner | Operations | IB-D5, IB-D6 | Production use |
| Budget | Finance | IB-D8 | Production use |
| Policy and network exceptions, with approver and expiry | Risk owner | IB-D3, IB-D6 | First build |

## Requirements and traceability

For provisioning requirements and verification steps, see the [VM Image Builder standard](../../standards/vm-image-builder.md).

IB-REQ-001 to 006 are **design requirements**. They come from the assumed
business need and repository guidance, and need owner agreement. No workload
acceptance criteria are supplied. A facts file is a YAML list of quoted source
statements that a script checks against the live pages.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| IB-SRC-001 | [VM Image Builder networking](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-networking). | Checked 2026-12-15: the ACI subnet provides the firewall path for `scriptUri` and `fileUri` storage. |
| IB-SRC-002 | Business need, an input from the adopting organisation. | Assumed. Not supplied. |
| IB-SRC-003 | [Facts file](../../../sources/claims/azure-vm-image-builder-platform.yaml) with quoted Microsoft Learn statements, cited inline. | Claims checked 2026-12-15. No independent verifier review. |
| IB-SRC-004 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). | Repository guidance. Revision unrecorded. |

| ID | Requirement and source | Response and trace | Acceptance and validation |
| --- | --- | --- | --- |
| IB-REQ-001 | Build and publish repeatable images (IB-SRC-002, 003). | IB-D4, IB-D5, IB-D10. | Build and deployment tests not run. Platform and consumer. |
| IB-REQ-002 | Protect build identity, inputs and network (IB-SRC-001, 004). | IB-D1–D3, IB-D6, IB-D9, IB-D10, IB-T1–T3. | Denied-access tests not run. Security. |
| IB-REQ-003 | Keep images available where needed (IB-SRC-002). | IB-D7, IB-T4. | Recovery targets and tests unverified. Platform. |
| IB-REQ-004 | Allocate and limit cost (IB-SRC-004). | IB-D8, GR-003. | Budgets and tag tests not run. Finance. |
| IB-REQ-005 | Monitor builds and manage image lifecycle (IB-SRC-002). | IB-D5, operating model. | The [candidate procedure](../../runbooks/vm-image-builder-operations.md) exists. Alerts and performed build/release checks remain open. Operations. |
| IB-REQ-006 | Trace implementation and controls before promotion (IB-SRC-004). | Deployment and guardrail tables. | No implementation evidence. Engineering. |

IB-D records are local recommendations, not architecture decision records (ADRs)
or accepted decisions.

## Platform architecture

### Terms

| Term | Meaning |
| --- | --- |
| Image template | The Azure resource that holds the source image, build steps and outputs. |
| Customiser, validator | A build step that changes the image, or one that tests it. |
| Build VM | The temporary VM that the customisers run on. |
| Staging resource group | The resource group where the service puts build resources, files and logs. |
| Compute Gallery, image definition, image version | The image store, a named type of image in it, and one release of that type. |
| Gen1, Gen2 | The Hyper-V generation of a VM image. |
| Security type | An image property such as `TrustedLaunchSupported`. |
| Trigger | A resource that starts a build when the source image changes. |
| Release gate | The checks a version must pass before consumers can use it. |

### Topology and flows

Logical view, version 0.4, 2026-12-08, guidance maturity, owner unverified. It
shows how a definition becomes a published image and where privilege sits.
Editable source:
[vm-image-builder-platform-logical.mmd](../../diagrams/vm-image-builder-platform-logical.mmd).
Solid arrows are required in this design. Dashed arrows are optional. The source
rendered in Mermaid preview on 2026-12-15. Visual review remains open. No deployed
component is shown.

```mermaid
flowchart LR
  accTitle: VM Image Builder logical architecture
  accDescr: The template starts a container instance and build VM. A release gate promotes tested images from the test gallery to consumer release.
  pipeline["Recommended: source control and pipeline"]
  template["Image template and user-assigned identity"]
  source["External: Marketplace or custom source image"]
  files["Recommended: controlled artefact storage"]
  subgraph build["Trust boundary: privileged build environment"]
    logs["Staging resource group storage account and build logs"]
    aci["Container instance, delegated subnet in your network"]
    vm["Temporary build VM, separate subnet in your network"]
  end
  testgallery["Recommended: test gallery, no consumer access"]
  gate["Recommended: release gate, scan and test deployment"]
  gallery["Recommended: release gallery"]
  consumers["External: consumer VMs and scale sets"]

  pipeline -->|"deploy and run"| template
  template -->|"start build"| aci
  aci -->|"deploy and customise"| vm
  source -->|"base image"| vm
  files -.->|"scriptUri and fileUri files"| aci
  files -.->|"downloads made by your scripts"| vm
  aci -->|"write logs"| logs
  template -->|"distribute image version"| testgallery
  testgallery -->|"candidate version"| gate
  gate -->|"promote passed version"| gallery
  consumers -->|"deploy from version"| gallery
```

Text view:

1. A pipeline deploys and runs an image template.
2. The service runs a container instance that deploys a temporary build VM on a
   separate subnet ([networking](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-networking)).
3. The result goes to a test gallery.
4. Only a version that passes the release gate reaches the release gallery that
   consumers deploy from.

When a build finishes, build resources are deleted except the staging resource
group and its storage account ([overview](https://learn.microsoft.com/azure/virtual-machines/image-builder-overview)). Those remain until you delete
the template.

### Deployment view

Show the supplied build-network option, temporary build components and image promotion. The image template is a management resource.

![VM Image Builder isolated build. Show the supplied build-network option, temporary build components and image promotion. The image template is a management resource.](../../diagrams/vm-image-builder-platform-deployment.drawio.svg)

Staging resources and build logs have their own lifecycle. Verify network and cleanup behaviour for the selected operating system and API. Public IP guidance conflicts.

[Editable Draw.io source](../../diagrams/vm-image-builder-platform-deployment.drawio). Guidance only,
not a deployed topology. Independent visual inspection and configuration
validation remain open.

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Image template | Build definition, IB-REQ-001. | `Microsoft.VirtualMachineImages/imageTemplates` ([template reference](https://learn.microsoft.com/azure/templates/microsoft.virtualmachineimages/imagetemplates)). API version 2024-02-01 and later enforces field case. 2019-05-01-preview is deprecated but still supported ([release notes](https://learn.microsoft.com/azure/virtual-machines/image-builder-api-update-release-notes)). | Platform. No configuration evidence. |
| Template identity | Distribution, IB-REQ-002. | A user-assigned identity with permission to read and write images ([overview](https://learn.microsoft.com/azure/virtual-machines/image-builder-overview)). It is not added to the build VM automatically ([template reference](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json)). | Identity and platform. Grants not tested. |
| Build network | Isolation, IB-REQ-002. | The network must be in the service region. The container instance subnet differs from the build subnet ([networking](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-networking)) and is delegated to Container Instances ([template reference](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json)). | Network. Untested. |
| Build VM | Customisation, IB-REQ-001. | Default size is `Standard_D1_v2` for Gen1 and `Standard_D2ds_v4` for Gen2 (see the retirement warning). The output keeps the source Hyper-V generation. `TrustedLaunchSupported` works only when source and distributed image are both of that type ([overview](https://learn.microsoft.com/azure/virtual-machines/image-builder-overview)). | Platform. Sizes unmeasured. |
| Compute Gallery | Publication, IB-REQ-001, 003. | Images are encrypted at rest with 256-bit server-side encryption by default ([image encryption](https://learn.microsoft.com/azure/virtual-machines/image-version-encryption)). Managed images are a legacy target. Use the gallery for production ([reliability](https://learn.microsoft.com/azure/reliability/reliability-vm-image-builder)). | Platform. Unverified. |

The service is offered only in listed regions, although images can be distributed
elsewhere ([overview](https://learn.microsoft.com/azure/virtual-machines/image-builder-overview)).

**Set image definition properties explicitly.** From API version 2025-03-03, new
image definitions default to `hyperVGeneration` `V2` and `SecurityType`
`TrustedLaunchSupported`
([Compute Gallery](https://learn.microsoft.com/azure/virtual-machines/azure-compute-gallery)). Microsoft lists this under a **preview** section.
Match both values to your source image.

### Network behaviour to verify

Sources conflict on public IP addresses when you supply no virtual network:

- The [overview](https://learn.microsoft.com/azure/virtual-machines/image-builder-overview) says the build also deploys a public IP and network
  security group (NSG).
- The [networking page](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-networking), marked for Linux VMs, says no public IP is
  deployed for direct connectivity.

Inspect the resources a build creates before relying on either (IB-OPEN-001).
Do not claim a private build from the absence of a public IP alone. Check the
actual staging resource group, delegated container instance subnet, separate
build subnet, outbound paths and storage access. Test the selected operating
system and template API version, and verify cleanup after success and failure.

Virtual networks created after 31 March 2026 default to private subnets without
default outbound access ([release notes](https://learn.microsoft.com/azure/virtual-machines/image-builder-api-update-release-notes)).
When you supply the subnets: give the container instance subnet an outbound path,
and the build subnet one only where a build or validation VM needs it. The
container instance subnet must allow outbound access to the internet and to the
build subnet. For supplied subnets, the [template reference](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json) requires these
flows to be allowed:

| Source | Destination | Port | Direction | Action |
| --- | --- | --- | --- | --- |
| Container instance subnet | Internet | 443 (container image) | Outbound | Allow |
| Container instance subnet | Internet | 445 (Azure Storage file share) | Outbound | Allow |
| Container instance subnet | Build subnet | 22 (Linux) or 5986 (Windows) | Outbound | Allow |
| Container instance subnet | Build subnet | 22 (Linux) or 5986 (Windows) | Inbound to the build subnet | Allow |
| Build subnet | Whatever your build or validation scripts need | As needed | Outbound | Allow only where needed |

Default NSG rules generally allow the container instance to build VM flows. If
you add rules, keep every flow above allowed.

Allow-listing service IP addresses on storage account firewalls is not supported
([networking](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-networking)).

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies subscription, region and policy scope, including for staging resources (IB-D6). | Policy effects on staging resources untested. |
| Identity | Platform scopes the template and build VM identities (see [prerequisites](#prerequisites)). | Reviews unverified. |
| Networking | Network team provides subnets, egress and Domain Name System (DNS). | Windows topology behaviour unverified. |
| Security | Check the Key Vault limit below. | No exception approved. |
| Monitoring | See monitoring below. | Template diagnostics, metrics, alerts and audit of staging data access unverified. |

#### Monitoring

- Watch [Azure Service Health](https://learn.microsoft.com/azure/reliability/reliability-vm-image-builder) for the build region.
- Fail the pipeline and alert when `lastRunStatus` does not report success.
- On a schedule, check the age of the newest released version. This also catches
  builds that the pipeline did not start.
- If you use triggers, also check that they are still active (IB-D5).
- Export the Activity log. Alert on template creation and runs, role assignment
  changes and gallery version changes.
- Keep needed build logs outside the staging storage account. Treat copies as
  sensitive: restrict access and set an agreed retention.

Maximum image age, log retention and alert owner are inputs.

#### Key Vault with public access disabled

VM Image Builder
[does not support](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-troubleshoot) using a Key Vault with public access disabled. The page
shows template deployment failing with `RequestDisallowedByPolicy` and says to
create the vault with public access enabled. Which vault and which build types
are affected is unverified (IB-OPEN-001).

1. Do not enable public access on an existing vault, or one that holds secrets,
   because of this note alone.
2. Hold the affected build until IB-OPEN-001 is resolved, or an exception under
   GR-001 is approved.
3. Record the reason, compensating controls, accountable approver and expiry.
   Your organisation names the approver.

## Technical design and decisions

These are recommendations, not accepted decisions or Microsoft requirements,
except where a linked page states product behaviour or Microsoft advice.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| IB-D1 | IB-REQ-002 | Limit the user-assigned identity to the image, storage and network actions it needs. The one broad grant is Contributor on the staging resource group (IB-D6). Where a script needs secrets, consider a separate build VM identity. The template identity then needs [Managed Identity Operator](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json) on it. Deploy and run templates with a separate least-privilege pipeline identity. Restrict who can assign the template identity, because they can use its privileges. Require review before a run. | Recommended. Identity and security. |
| IB-D2 | IB-REQ-002 | Bring both the build VM and container instance subnets. Microsoft [recommends this topology](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-networking) for most scenarios because you control both. You then operate egress and rules. It needs API version 2024-02-01 or later. The template identity needs [subnet join permission](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json) on the container instance subnet. | Recommended. Network. |
| IB-D3 | IB-REQ-002 | For firewalled artefact storage that holds `scriptUri` or `fileUri` files, [allow the container instance subnet](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-networking) on the storage account firewall. Do not allow-list service IP addresses. The container instance subnet and the storage account must be able to reach each other. See [artefact storage access](#artefact-storage-access). | Recommended. Network and platform. |
| IB-D4 | IB-REQ-001 | Publish versioned images to Compute Gallery and keep definitions in source control. The service [does not replace backup and recovery](https://learn.microsoft.com/azure/reliability/reliability-vm-image-builder). | Recommended. Platform. |
| IB-D5 | IB-REQ-001, 005 | Rebuild on an agreed schedule from patched sources, started by your pipeline. Scan and deploy-test before release, and define how consumers leave old versions. Set a current-series [build VM size](https://learn.microsoft.com/azure/virtual-machines/sizes/lifecycle/retirements-and-capacity-restrictions) explicitly in every template, including Gen1 and Windows builds, rather than relying on the default. See [rebuild triggers and sources](#rebuild-triggers-and-sources). | Recommended. Platform and consumer. |
| IB-D6 | IB-REQ-002 | Treat the staging resource group and template as privileged and restrict access to both. [Supply your own staging resource group](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json) so access, tags and policy scope exist before a build. See [staging resource group](#staging-resource-group). | Recommended. Security and governance. |
| IB-D7 | IB-REQ-003 | Choose target regions and replica storage for the release gallery per recovery need, and keep earlier versions. Give the test gallery only what the gate needs. Microsoft advises at least [three replicas for production images](https://learn.microsoft.com/azure/virtual-machines/azure-compute-gallery). If publishing must continue when the gallery's home region is lost, run a second gallery in another region. Give it its own tested build and release path, and have consumers change their image reference to it. Otherwise publishing stops until the region recovers, and the service owner accepts that. More replicas, regions and galleries cost more. | Recommended. Service owner. |
| IB-D8 | IB-REQ-004 | Tag resources and set budgets. Delete old templates and versions, including rejected test candidates, under an agreed retention rule. Check outputs and consumers first. The minimum number or age of versions kept for rollback and the build timeout are inputs. [Gallery limits](https://learn.microsoft.com/azure/virtual-machines/azure-compute-gallery) per subscription and region are 100 galleries, 1,000 image definitions and 10,000 image versions. A version can have at most 100 replicas. | Recommended. Platform and finance. |
| IB-D9 | IB-REQ-002, 003 | Let only the build identity write to the test gallery and only the release role write to the release gallery. Consumers read the release gallery only. Do not share publicly, with a community or across tenants without approval. List the subscriptions that may deploy. Protect the release gallery with a [resource lock](https://learn.microsoft.com/azure/virtual-machines/azure-compute-gallery). On released versions, consider turning on `BlockDeletionBeforeEndOfLife` (it blocks deletion before the end-of-life date, so set that date) and setting `safetyProfile.allowDeletionOfReplicatedLocations` to `false`. Test each protection. | Recommended. Platform and security. |
| IB-D10 | IB-REQ-001, 002 | Distribute to a separate test gallery and promote only versions that pass scanning and a test deployment. See [release and promotion](#release-and-promotion). | Recommended. Platform and security. |

### Artefact storage access

| Access scenario | What the guidance establishes | Network path and identity |
| --- | --- | --- |
| AIB artifact access for `scriptUri` and `fileUri` | The AIB component running in the Azure Container Instance (ACI) accesses firewall-protected storage (IB-SRC-001). | Allow the ACI subnet on the storage firewall. The permissions page identifies [Storage Blob Data Reader](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-permissions-cli) for the container. |
| Build VM downloads made by customizer scripts | The build VM uses a separate subnet. Its own storage download path and identity are not established (IB-OPEN-006). | Unverified. Plan and test the build-subnet route and a build VM identity if needed. |

The [permissions page](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-permissions-cli) says that, for storage access, the service uses the
template identity only when you submit the template. The build VM cannot use it
during the build.

- Use managed identity access. Do not allow anonymous blobs, and do not embed
  shared access signature (SAS) tokens or keys.
- Set minimum TLS 1.2 or higher on the storage account (GR-002).
- Test private DNS resolution and a denied path (GR-001).
- GR-001 makes private endpoints the default. The networking guidance describes
  a storage firewall rule, not private-endpoint access. Whether VM Image Builder
  supports private endpoints for artefact storage remains unverified
  (IB-OPEN-006). Confirm the storage account's public network setting and record
  a GR-001 exception if the selected path leaves public access enabled.

### Staging resource group

A staging group you supply must be empty, in the template's region and not used
by another template ([template reference](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json)). Put nothing else in it.

- Grant the template identity Contributor on this group only. The page also
  accepts Owner. Do not use Owner, because it can also assign roles.
- **Windows source image with your own staging group and virtual network:** also
  grant Contributor on the group to the Azure VM Image Builder first-party
  service principal. Without it, the build fails with a
  [disk authorisation error](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-troubleshoot).
- Verify that Azure Policy [does not block](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-troubleshoot) the resources the service
  needs. The exact list depends on the network configuration in the template. The
  page lists:
  - an `IT_` resource group
  - a storage account **without a firewall**
  - Container Instances
  - virtual network resources
  - private endpoints
  - Azure Files.
- A storage account without a firewall conflicts with a deny-public-network
  policy. Record a GR-001 exception for the staging group, with scope, controls,
  approver and expiry.
- Agree any other policy exemptions for resources the service creates, with scope
  and expiry.

### Rebuild triggers and sources

| Option | Pick when | Trade-off |
| --- | --- | --- |
| Pipeline schedule (recommended) | You want rebuilds on a fixed interval and failures visible in the pipeline. | You operate the schedule. |
| [Source image trigger](https://learn.microsoft.com/azure/virtual-machines/image-builder-triggers-how-to) | A new source image must start a build. Triggers were [released as preview](https://learn.microsoft.com/azure/virtual-machines/image-builder-api-update-release-notes), and current support status is unverified. | The pipeline does not see these runs unless you monitor them. |

A trigger is deactivated after multiple consecutive build failures
([triggers](https://learn.microsoft.com/azure/virtual-machines/image-builder-triggers-how-to)). A successful manual build reactivates it. A healthy trigger
reports `Healthy` and "Trigger is active."

A source version of `latest` is resolved when the build runs
([template reference](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json)). That picks up patches but does not repeat the
same input. Record the exact source version each build used. Set `sha256Checksum`
on customiser and validator files so that changed content fails validation.

### Release and promotion

The promotion method is unverified.

- Candidate method, not tested: the release role creates a release gallery
  version [from the test gallery version](https://learn.microsoft.com/azure/virtual-machines/image-version).
  That page lists another gallery in the same subscription as a source. Verify
  any other arrangement, such as galleries in different subscriptions or tenants,
  before using it (IB-OPEN-005). Give the release role read access to the test
  gallery version.
- Match the two image definitions: operating system type, generalised state,
  generation, security type and any purchase plan. Verify the full list.
- With customer-managed keys this copy method does not work (see the warning).
  The alternative method is unverified (IB-OPEN-005).
- [`excludeFromLatest`](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json) in one gallery is a weaker alternative. It only
  stops a version being used as the latest, and removes the access separation in
  IB-D9.
- Templates can also run [validators](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json) during the build. Use them in
  addition to the gate, not instead of it. Keep `continueDistributeOnFailure` at
  its default of `false`.

### Build behaviour and limits

- Build timeout defaults to 240 minutes, with a minimum of 6 and a maximum of 960
  ([template reference](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json)).
- For end-to-end encryption at rest of the build VM, choose a supported build
  size with no local temporary disk ([template reference](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-json)). The Gen2
  default has a [local temporary disk](https://learn.microsoft.com/azure/virtual-machines/sizes/general-purpose/ddsv4-series), so set another size.
- Builds need the `Microsoft.ContainerInstance` resource provider registered and
  enough Container Instances quota ([reliability](https://learn.microsoft.com/azure/reliability/reliability-vm-image-builder)).
- The File customiser suits only downloads under 20 MB
  ([troubleshooting](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-troubleshoot)).
- Scripts that configure a firewall can block the ports the build uses. The same
  page covers SSH and WinRM (Windows Remote Management) changes.
- There is a limit of 100 [triggers](https://learn.microsoft.com/azure/virtual-machines/image-builder-triggers-how-to) per region per subscription.

### Reliability and recovery

| Behaviour | Design response |
| --- | --- |
| No availability SLA, no zone-resilience guarantee, single region and no built-in multiregion failover. To keep building through a region outage you run independent build environments in several regions. | Decide whether delayed builds are acceptable. If not, add a second build environment and check where it publishes (IB-D7). |
| Gallery replicas default to locally redundant storage, which is not resilient to zone failures. | Choose zone-redundant storage per target region where required. |
| Replication is asynchronous. A version is usable in a region only after replication finishes. | Check replication before release or rollout. |
| If the gallery's home region is unavailable, gallery resources cannot be created or updated. | A second build environment cannot publish to that gallery. Follow IB-D7: switch to the second gallery, or record that releases stop. Test deployment from existing replicas. Behaviour is unverified. |
| Unplanned geo-failover of VHD storage can lose data not yet replicated. | Do not rely on a VHD output as the only copy. |

Source for the behaviour column:
[reliability in VM Image Builder](https://learn.microsoft.com/azure/reliability/reliability-vm-image-builder).

## Security and threat model

Assets include scripts, artefacts, identities, the staging resource group, logs
and published images. Anyone with access to the template can run, delete or
tamper with it ([best practices](https://learn.microsoft.com/azure/virtual-machines/image-builder-best-practices)). The service delegates the template and
build VM identity privileges to resources in the staging resource group.

- Do not put credentials in the template or in customiser or validator files.
- Do not print secrets from scripts, because output can reach the build log.

A formal threat model and risk acceptance are missing.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| IB-T1: tampered scripts, artefacts or gallery versions reach consumers | IB-REQ-002 | IB-D1, D9. Control write access, pin sources, check file checksums, review changes, lock templates and alert on changes. Withdraw bad versions. A lock does not replace access control. Platform. | Review evidence absent. Compromised upstream source remains. |
| IB-T2: a secret or credential is left in the image or a build log | IB-REQ-002, GR-002 | Keep secrets out of files and script output. Scan at the release gate (IB-D10). Restrict log copies. If a secret is found, rotate it and withdraw any affected version. Security. | Scan not implemented. Undetected secret remains possible. |
| IB-T3: the build network or identity reaches more than needed | IB-REQ-002, GR-001 | IB-D1, D2, D6. Security and network. | Denied-path tests not run. |
| IB-T4: images are unavailable during an outage | IB-REQ-003 | IB-D7. Platform. | Recovery test not run. Build outage remains. |

Encryption options for the staging storage account, build disks and template
resource, and minimum TLS settings for service-created resources, are unverified.

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| IB-REQ-001–006 | [VM Image Builder template pattern](../../patterns/compute/imagebuilder-standard.md) (guidance, offline example only). See the [compute index](../../patterns/compute/README.md). | Registers an image template in Terraform. Candidate builds, promotion and Azure validation remain separate and untested. |

## Well-Architected Framework and evidence

Platform assessment only, not certification.

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | IB-REQ-003, IB-D4, D7 | Targets and outage exercise missing. |
| Security | IB-REQ-002, IB-D1–D3, D6, D9, D10 | Private networking and a release gate add dependencies. Tests missing. |
| Cost Optimization | IB-REQ-004, IB-D8 | See cost drivers below. No estimate supplied. |
| Operational Excellence | IB-REQ-005, IB-D5 | Build monitoring and image age reporting missing. |
| Performance Efficiency | IB-REQ-001 | Choose build size from measured customisation load. |

Cost drivers to control:

- **Per build:** build size and duration, rebuild frequency, release gate scans
  and test VMs.
- **Accumulating:** versions times regions times replicas, rejected test
  candidates, retained staging storage, build logs and Activity log exports.
- **Standing:** outbound networking for private subnets, and any second gallery
  and build environment.

Compute, networking and storage are charged, and distribution may add egress
charges ([overview](https://learn.microsoft.com/azure/virtual-machines/image-builder-overview)). Azure Hybrid Benefit for Windows Server is not
supported.

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Agree supported images, regions and the checks that release a version. | Test-deploy the image and application layer. | Acceptance unverified. |
| Operations | For failures, read `lastRunStatus` and the customisation log ([troubleshooting](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-troubleshoot)). Logs sit in the staging storage account. Act on the build, image age and trigger alerts. | Report image defects. | The [candidate procedure](../../runbooks/vm-image-builder-operations.md) exists. Alerts and performed build/release checks remain open. Keep needed logs before deleting a template. |
| Change | Create a replacement template from source control with a **new** staging group, with its role grants, tags, exemptions and access limits. Test, then retire the old one. | Validate the new version before rollout. | Rollback means redeploying an earlier version. Untested. Pipeline permissions for creating groups and grants are unverified. |
| Exceptions | Record scope, risk, controls, approver and expiry. | Risk owner accepts explicitly. | None evidenced. |
| Retirement and offboarding | Check what still uses a version and which outputs a template holds before deleting. After deleting a template, remove its old staging group if it remains, with its grants and exemptions. | Move to a supported version. | Procedure unverified. |

To withdraw a bad or compromised version, the platform service owner:

1. Stops new deployments of the version, including through any latest-version
   reference (method to verify).
2. Disables triggers and suspends any suspect build or pipeline identity access.
3. Preserves the logs.
4. Notifies consumers and security at once, so they can isolate affected
   machines.
5. Finds running machines and scale sets that use the version.
6. Rotates any exposed secrets.
7. Fixes the cause, rebuilds and releases through the gate.
8. Has consumers replace affected machines, and records the outcome. Delete the
   version only after consumer references are cleared.

## Deployment and guardrails

### Prerequisites

Register these resource providers ([quickstart](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder)):
`Microsoft.VirtualMachineImages`, `Microsoft.Compute`, `Microsoft.KeyVault`,
`Microsoft.Storage`, `Microsoft.Network` and `Microsoft.ContainerInstance`. Each
build might deploy one container instance of four standard cores, so check
[quota](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-troubleshoot). Delegate the container instance subnet to
`Microsoft.ContainerInstance/containerGroups` ([networking](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-networking)).

Ask your identity team for these grants. Who grants them is an input from your
organisation.

| Identity | Scope | Role or actions |
| --- | --- | --- |
| Template identity | Distribution resource group | Gallery [actions](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-permissions-cli): `Microsoft.Compute/galleries/read`, `Microsoft.Compute/galleries/images/read`, `Microsoft.Compute/galleries/images/versions/read`, `Microsoft.Compute/galleries/images/versions/write` |
| Template identity | Distribution resource group | Also listed for distribution: `Microsoft.Compute/images/write`, `Microsoft.Compute/images/read`, `Microsoft.Compute/images/delete` |
| Template identity | Source image resource group (custom source only) | Read actions on the [permissions page](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-permissions-cli) |
| Template identity | Virtual network resource group | `Microsoft.Network/virtualNetworks/read`, `Microsoft.Network/virtualNetworks/subnets/join/action` |
| Template identity | Artefact storage container | Storage Blob Data Reader |
| Template identity | Staging resource group | Contributor |
| Template identity | Each build VM identity (if used) | Managed Identity Operator |
| Azure VM Image Builder service principal | Staging resource group (Windows source with your own group and network) | Contributor |
| Pipeline identity | Template and its resource group | Unverified (IB-OPEN-006) |
| Build VM identity | Only what its scripts read | Depends on your scripts |

Role changes can take up to about 30 minutes to take effect
([quickstart](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder)).

### Getting started

No repository path has been tested. Microsoft's
[Linux and Azure CLI quickstart](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder) shows the basic commands. It is not a
tested repository path and does not apply this design's separation or network
choices. Roles below are recommended.

| Step | Role | Depends on | Expected result |
| --- | --- | --- | --- |
| 1. Supply the [inputs](#decisions-and-inputs-to-supply) and approve any exceptions. | Service and risk owners | IB-D3, D6 | Values and approvals recorded. |
| 2. Check the service region, register providers and check quota. | Platform | IB-D2 | Each provider shows `Registered`. |
| 3. Create the build and container instance subnets, egress and DNS. | Network | IB-D2 | Flows in the network table are allowed. |
| 4. Create test and release galleries and image definitions. The service does not create them ([quickstart](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder)). | Platform | IB-D7, D9 | Definitions show the intended generation and security type. |
| 5. Prepare artefact storage. | Platform and network | IB-D3 | Denied path fails. |
| 6. Create the staging resource group. | Platform | IB-D6 | Group is empty and in the template's region. |
| 7. Create identities and grants. | Identity | IB-D1, D3, D6 | Role assignments are listed at each scope. Allowed artefact read succeeds. |
| 8. Submit the template. | Pipeline | IB-D5 | `provisioningState` is `Succeeded` ([triggers](https://learn.microsoft.com/azure/virtual-machines/image-builder-triggers-how-to)). |
| 9. Run the build. | Pipeline | IB-D5 | `lastRunStatus.runState` is `Succeeded`. |
| 10. Test and promote the version. | Security and platform | IB-D10 | The version passes the gate and appears in the release gallery. |

### How you know it worked

1. Read the template status:

   ```azurecli
   az image builder show --name $imageTemplateName  --resource-group $imageResourceGroup
   ```

   `lastRunStatus.runState` is `Succeeded`. Other
   [values](https://learn.microsoft.com/python/api/azure-mgmt-imagebuilder/azure.mgmt.imagebuilder.models.imagetemplatelastrunstatus) are `Running`, `Canceling`, `PartiallySucceeded`, `Failed` and
   `Canceled`. This design does not treat any of them as success.
2. On failure, open `customization.log` or `validation.log` in the `packerlogs`
   container of the staging storage account ([troubleshooting](https://learn.microsoft.com/azure/virtual-machines/linux/image-builder-troubleshoot)).
3. Find the new image version in the test gallery.
4. Check that [replication status](https://learn.microsoft.com/azure/virtual-machines/azure-compute-gallery) is complete for each target region.
5. Deploy a VM from the version and confirm that your customisations are present.
6. Record the release gate result. Pass criteria are an input.

### Implementation status

| Requirements | Pattern and component | Root and dependencies | Status and owner |
| --- | --- | --- | --- |
| IB-REQ-001–006 | [Candidate-template pattern](../../patterns/compute/imagebuilder-standard.md) and [module](../../../infra/terraform/modules/compute/vm-image-builder/README.md) exist. The module registers a manual candidate template, not a production build service. Microsoft shows the resource through the [AzAPI provider and lists an Azure Verified Module](https://learn.microsoft.com/azure/templates/microsoft.virtualmachineimages/imagetemplates) for image templates. | [Reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a composition location, not a verified image build root. | No deployment evidence. Engineering. |

The [example](../../../infra/terraform/examples/vm-image-builder/README.md) pins AzureRM 4.81.0.
It registers API 2024-02-01 with auto-run disabled, separate build/container subnets and one regional candidate replica.
The [procedure](../../runbooks/vm-image-builder-operations.md) maps the standard's requirements to operational checks.
Template registration and mock plans do not prove build execution, image scanning, promotion or recovery.

**This repository has no automated control for image templates or galleries.** A
passing Checkov or Open Policy Agent (OPA) run proves nothing about them. Manual
review is the only control.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| IB-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | None. | None. | None. | Manual review of build, artefact and staging network paths. |
| IB-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | None. | None. | None. | Manual review of encryption and identity. |
| IB-REQ-004, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | None. | None. | None. | Check tags, including staging resources. |

## Current guardrail applicability

GR-004–012 apply to the service scope below, including its external dependencies.
Trace IB-REQ-001–006 through the [vm-image-builder standard](../../standards/vm-image-builder.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Distinguish template submission identity from build-VM identity. IB-REQ-001–006. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Separate staging, artefact-read, candidate-write and production promotion grants. IB-REQ-001–006. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Scan candidate images and logs for secrets before release. IB-REQ-001–006. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Retain build status, artefact provenance and release decisions. IB-REQ-001–006. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Preserve source artefacts and independently replicated released images. IB-REQ-001–006. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Pin source image, scripts, build tools and supported API version. IB-REQ-001–006. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve staging, logs and gallery replica locations. IB-REQ-001–006. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review candidate scan and provenance before a separate production promotion. IB-REQ-001–006. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Detect changed templates, stale images and unexpected staging resources. IB-REQ-001–006. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

Suggested gates need agreement with the repository owner. All remain open.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, requirements and gaps reviewed. | Platform architect and service owner: unverified. |
| Architecture approval | Threat model, trade-offs, exceptions and responsibilities accepted. | Architecture, security and operations: no evidence. |
| Deployable | Pattern, root, versions, control tests and runbooks verified. | Engineering and security: no evidence. |
| Environment verification | Actual build resources, network paths, roles, locks and replication checked. | Environment owner: unverified. |

## Validation checklist

- [ ] Verify region support, quota and source image compatibility. Pass: build
      region is listed, source type is supported and quota is available.
- [ ] Inspect resources created by a test build. Pass: every resource, including
      any public IP, is expected and covered by an exception where needed.
- [ ] Test denied access to the template, staging group and network. Pass: each
      attempt is refused.
- [ ] Deploy-test an image in each target region. Pass: the VM starts with the
      customisations.
- [ ] Test that consumers cannot deploy an unreleased version. Pass: deployment
      is refused.
- [ ] Test build failure and image age alerts. Pass: the alert owner receives
      each one.
- [ ] Exercise failed build, template replacement, version withdrawal and
      retirement. Pass: logs are kept, no new deployment uses the withdrawn
      version and no old grants remain.

## Open items

| ID | Related IDs | Gap and action | Owner | Status |
| --- | --- | --- | --- | --- |
| IB-OPEN-001 | IB-D2 | Verify public IP behaviour without a supplied network, Windows networking, and which Key Vault and build types the public access limit affects. | Network and evidence verifier | Open |
| IB-OPEN-002 | IB-REQ-006 | Assess the module, state boundary and control coverage. | Engineering and policy owners | Open |
| IB-OPEN-003 | IB-REQ-002 | Verify encryption options, TLS settings and diagnostics. | Security and evidence verifier | Open |
| IB-OPEN-004 | IB-REQ-001, 003 | Verify template and concurrent build limits, trigger support status and service status. No retirement notice found for the service is not a support commitment. | Platform and evidence verifier | Open |
| IB-OPEN-005 | IB-D6, D9, D10 | Verify version deletion effects and recovery, the effect of deletion protections, promotion and withdrawal methods (including with customer-managed keys), and whether staging storage exposure can be reduced. | Platform, security and evidence verifier | Open |
| IB-OPEN-006 | IB-D1, D3 | Verify private endpoint support for `scriptUri` and `fileUri` storage, the build VM route and identity for script downloads, and pipeline identity permissions. | Network, identity and evidence verifier | Open |

## Related artefacts and sources

See IB-SRC-001–004, the
[compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md),
[compute patterns](../../patterns/compute/README.md) and the
[diagram standard](../../diagrams/README.md).
