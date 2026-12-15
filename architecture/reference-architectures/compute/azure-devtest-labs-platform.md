---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure DevTest Labs platform reference architecture

## Terraform coverage

The [module](../../../infra/terraform/modules/compute/devtest-labs/README.md) and [example](../../../infra/terraform/examples/devtest-labs/README.md) include an optional `new_lab` input. Schedule shutdown in an existing lab or create a lab with its own network, size and count policies and a disposable Linux VM without a public IP. Check effective policies and private administration before admitting users.

The profile covers one configuration. The service owner still needs to verify the deployed controls and recovery steps.

## Document information

| Field | Value |
| --- | --- |
| Maturity and version | Guidance, not deployable. Version 0.3 |
| Domain | Compute, with dependencies on identity, networking, security, management and governance |
| Owner | Platform service owner: unverified |
| Last reviewed | Unverified. Written 2026-12-08 |

## Business need and platform outcome

This is guidance for running Azure DevTest Labs as a shared service. DevTest
Labs lets developers and testers create and manage Azure virtual machines (VMs)
for development and testing
([overview](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-overview)).

- **Use it** if several teams need self-service development, test or training VMs
  within central limits.
- **Do not use it** for production workloads, durable data or a managed desktop
  service.
- **Decide** whether to adopt it (DL-D1), then the limits, access path, outbound
  path and cost owners (DL-D2 to DL-D11).
- **Next:** read the warnings, then follow the [build checklist](#build-checklist)
  before you invite users.

The business need is an input from the adopting organisation (DL-SRC-001). No
business case, baseline, funding or approval evidence has been supplied.

### Terms

DevTest Labs uses these terms
([concepts](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-concepts)):

- **Lab:** the infrastructure that groups resources such as VMs, with its users
  and policies.
- **Artefact** (Microsoft spells it artifact): a tool, action or software added
  to a lab VM during or after creation.
- **Base image:** a VM image used to create lab VMs. It can have software and
  settings already installed.
- **Custom image:** a VM image made from an existing VM or virtual hard disk.
- **Formula:** a list of default property values for creating a lab VM.
- **Environment:** a set of Azure resources that a template defines and that
  lab users create together.
- **Environment template:** the Azure Resource Manager (ARM) template that
  defines an environment.
- **Repository:** a Git repository that holds artefacts or templates for a lab.

## Warnings before adoption

- **Permanent deletion:** deleting lab VMs and labs cannot be undone. Deleting a
  lab leaves its resource group, and resources you created manually in that
  group, behind
  ([delete a lab or VM](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-delete-lab-vm)).
- **Expiry deletes the VM:** a VM expiration date automatically deletes the VM
  after that date
  ([VM templates and expiry](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-use-resource-manager-template)).
  Before you set one, require notice to the owner and export of needed work.
  Name a person who is responsible for the date. Whether you can change the date
  later is unverified (DL-OPEN-006).
- **Data corruption:** manually deleting information in the lab storage account
  can corrupt data or cause VM creation errors
  ([lab storage](https://learn.microsoft.com/azure/devtest-labs/encrypt-storage)).
- **Public exposure by default:** the default lab subnet has a shared public IP
  enabled, and VMs in it use that address by default
  ([shared IP](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-shared-ip)).
- **Public environment templates are on by default:** a new lab has
  **Public environments** set to **On**. All templates in that public repository
  are then available to lab users
  ([environments](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-create-environment-from-arm)).
  Set it to **Off** and connect no private template repository until you meet
  [DL-D10](#environments-dl-d10).
- **Not for production:** this design excludes production workloads. Resources
  in a Dev/Test offer subscription are for development and testing only, with no
  uptime guarantee. In an enterprise Dev/Test subscription, only active Visual
  Studio subscribers can use those resources
  ([governance guidance](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-guidance-governance-resources)).
  Training users without that subscription need a different subscription offer.
  Licensing is an input from the adopting organisation.

## Applicability and boundaries

Use this design for disposable development, test and training machines. Compare
the alternatives below and the
[compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md)
before adopting. The adopting organisation supplies region, naming, tag values,
targets, approvals and risk acceptance. The design assumes shared identity,
connectivity, DNS, governance and monitoring services. Their owners and
readiness are unverified.

### Platform service contract

| Element | Recommended scope or gap | Owner and evidence |
| --- | --- | --- |
| Consumers and interfaces | Lab users create and manage VMs in a lab. Eligible teams and permitted environment templates are still to be decided. | Platform and consumer roles recommended. DL-SRC-002. |
| Variants and prerequisites | Agree a catalogue of allowed sizes, base images, artefacts, templates and network placement. Cost owner, user list and data classification are inputs. | Platform, security and consumer roles. Agreement unverified. |
| Expectations | Availability, support hours, recovery, capacity and cost allocation targets are unverified. | Service and business owners to agree. No service level objective (SLO) evidence. |
| Responsibilities | Recommended: the platform team owns labs, policies, repositories and networking. Lab users own the contents of their VMs. | Responsibility agreement unverified. |

## Service status and alternatives

No retirement announcement for DevTest Labs was found when the facts file was
gathered. That is not a support commitment. Check again before adopting.

Related services are retiring, so do not treat them as long-term replacements.

| Service | Status |
| --- | --- |
| Azure Deployment Environments | [Retires 22 February 2027](https://learn.microsoft.com/azure/deployment-environments/deployment-environments-retirement-guide). |
| Azure Lab Services | [Retires 28 June 2027](https://learn.microsoft.com/azure/lab-services/retirement-guide). |
| Microsoft Dev Box | [Retires 18 September 2028](https://learn.microsoft.com/azure/dev-box/dev-box-retirement-guide). Windows 365 is the recommended path. Architecture, licensing, management, networking, image delivery and self-service can differ. |

Compare these alternatives:

- Windows 365
- [Azure Virtual Desktop](azure-virtual-desktop-platform.md)
- deployment pipelines with infrastructure as code
- plain [virtual machines](azure-virtual-machine-platform.md) with policy and
  shutdown schedules

Their fit and cost against this need are **unverified**.

## Requirements and traceability

DL-REQ-001 to 006 are **design requirements**. They come from the assumed
business need and repository guidance, and owners have not agreed them. No
workload acceptance criteria are supplied.

| Source ID | Source and provenance | Verification |
| --- | --- | --- |
| DL-SRC-001 | Business need, an input from the adopting organisation. | Assumed. Not supplied. |
| DL-SRC-002 | [Facts file](../../../sources/claims/azure-devtest-labs-platform.yaml) with quoted Microsoft Learn statements, cited inline. | A script matches the quotes to the pages. Independent source check pending. |
| DL-SRC-003 | [GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md). | Repository guidance. Revision unrecorded. |

| ID | Requirement and source | Response and trace | Acceptance and validation |
| --- | --- | --- | --- |
| DL-REQ-001 | Self-service development and test VMs (DL-SRC-001, 002). | DL-D1 and the lab platform. | Consumer onboarding test not run. Platform and consumer. |
| DL-REQ-002 | Bound access and network exposure (DL-SRC-003). | DL-D3, D4, D6, D7, D9, D10, D11, GR-001, GR-002, DL-T1, T2, T6, T7. | Allowed and denied access and outbound tests not run. Security and network. |
| DL-REQ-003 | Limit and allocate cost (DL-SRC-001, 003). | DL-D2, DL-D8, GR-003, DL-T4. | Policy and tag tests not run. Platform and finance. |
| DL-REQ-004 | Protect work that must survive (DL-SRC-001). | DL-D2, DL-D5, DL-T5. | Rebuild and restore tests not run. Platform and consumer. |
| DL-REQ-005 | Operate labs and repositories (DL-SRC-001). | DL-D3 and the operating model. | The [shutdown procedure](../../runbooks/devtest-labs-operations.md) exists. Broader lab lifecycle procedures, alerts and live checks remain open. Operations. |
| DL-REQ-006 | Trace implementation and controls before promotion (DL-SRC-003). | Deployment and guardrail tables. | No implementation evidence. Engineering and security. |

DL-D records are local recommendations. They are not architecture decision
records (ADRs) or accepted decisions.

## Platform architecture

### Topology and flows

Logical view, version 0.3, 2026-12-15, guidance maturity, owner unverified. It
shows who changes the lab, who uses lab VMs and which paths cross trust
boundaries. Editable source:
[devtest-labs-platform-logical.mmd](../../diagrams/devtest-labs-platform-logical.mmd).
Solid arrows are required in this design. Dashed arrows are optional. The diagram
shows no deployed component. Its source passed validation and was rendered.
Visual inspection remains open.

```mermaid
flowchart LR
  accTitle: Azure DevTest Labs logical architecture
  accDescr: Owners set policies. Users create VMs and connect through Bastion. The lab uses repositories, storage and Key Vault. VM egress is filtered.
  owners["External: lab owners and platform operators"]
  users["External: lab users"]
  repos["Recommended: private artefact and template repositories"]
  subgraph lab["Trust boundary: lab and its subscription"]
    control["DevTest lab and policies"]
    store["Lab storage account"]
    secrets["Key vault per user who saves a secret"]
    bastion["Recommended: Azure Bastion in the lab network, public IP excluded by name from the deny policy"]
    vms["Lab VMs, private IP recommended"]
  end
  egress["Recommended: central firewall outside the public IP deny scope"]
  monitor["External: activity log alerts and cost reporting"]

  owners -->|"configure policies"| control
  users -->|"create and manage VMs"| control
  control -->|"create"| vms
  control -->|"read artefacts and templates"| repos
  control -->|"keep lab data"| store
  users -->|"connect"| bastion
  bastion -->|"RDP or SSH"| vms
  vms -->|"allowed destinations only"| egress
  control -.->|"keep user secrets"| secrets
  control -->|"operations and cost data"| monitor
```

Text view:

1. Owners configure a lab and its policies.
2. Users create VMs through the lab.
3. The lab reads artefacts and templates from repositories. It keeps its data in
   a storage account and saved user secrets in key vaults.
4. Users reach VMs by Remote Desktop Protocol (RDP) or Secure Shell (SSH)
   through Azure Bastion or an approved private path.
5. VMs reach only allowed destinations through a central firewall.
6. Operations and cost data go to monitoring and reporting that others own.

### Deployment view

Separate lab management from private access to lab VMs and controlled outbound connectivity.

![DevTest Labs private administration. Separate lab management from private access to lab VMs and controlled outbound connectivity.](../../diagrams/devtest-labs-platform-deployment.drawio.svg)

Lab policies, storage and user secret vaults are in the logical view. Disable shared and individual public IP creation for lab VMs and test exceptions independently.

[Editable Draw.io source](../../diagrams/devtest-labs-platform-deployment.drawio). Guidance only,
not a deployed topology. Independent visual inspection and configuration
validation remain open.

### Components, standards and interfaces

| Block | Role and requirement | Interface or dependency | Owner and evidence |
| --- | --- | --- | --- |
| Lab | Self-service boundary and policies, DL-REQ-001, 003. | `Microsoft.DevTestLab/labs` ([template reference](https://learn.microsoft.com/azure/templates/microsoft.devtestlab/labs)). | Platform. No configuration evidence. |
| Lab roles | Access, DL-REQ-002. | Owner, Contributor and DevTest Labs User ([concepts](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-concepts)). Users are automatically Owner of VMs they create ([add users](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-add-devtest-user)). | Identity and platform. Assignments unverified. |
| Lab identity | Deployments, DL-REQ-002. | Each lab has a system-assigned identity for the life of the lab ([lab identity](https://learn.microsoft.com/azure/devtest-labs/configure-lab-identity)). | Platform and identity. Grants unverified. |
| Repositories | Reuse and consistency, DL-REQ-005. | Private repositories can be shared across labs ([overview](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-overview)). A public artefact repository is available by default. Authentication can use a managed identity, GitHub app or personal access token ([artefact repository](https://learn.microsoft.com/azure/devtest-labs/add-artifact-repository)). | Platform. Repository review unverified. |
| Network and access | Reachability, DL-REQ-002. | Private-IP VMs cannot be reached by RDP from the internet ([shared IP](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-shared-ip)). With Azure Bastion browser connection, lab VMs need no public IP ([browser connection](https://learn.microsoft.com/azure/devtest-labs/enable-browser-connection-lab-virtual-machines)). | Network. Paths and DNS untested. |
| User key vaults | Secrets, DL-REQ-002. | The first time a user saves a secret, the lab creates a key vault for that user in the lab's resource group. Secrets include Windows passwords, public SSH keys and personal access tokens ([lab secrets](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-store-secrets-in-key-vault)). | Security and platform. DL-D11. |
| Disks and storage | Data at rest, DL-REQ-002. | Lab OS and data disks use platform-managed keys by default ([disk keys](https://learn.microsoft.com/azure/devtest-labs/encrypt-disks-customer-managed-keys)). The lab storage account uses a Microsoft-managed key unless you configure your own ([lab storage](https://learn.microsoft.com/azure/devtest-labs/encrypt-storage)). | Security and platform. Unverified. |

### Capacity limits

DevTest Labs has no built-in quotas or limits of its own. The Azure resources
that labs use have subscription quotas
([enterprise reference architecture](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-reference-architecture)):

- **Resource groups:** DevTest Labs creates a resource group for every new VM,
  and environments are also created in resource groups. Microsoft pages differ on
  the limit per subscription, so confirm it before sizing (DL-OPEN-003).
- **Storage accounts:** each lab consumes a storage account. The lab guide
  cites an older quota increase ceiling. The current
  [Azure limits](https://learn.microsoft.com/azure/azure-resource-manager/management/azure-subscription-service-limits)
  table lists 250 standard-endpoint accounts per region per subscription by
  default, up to 1,000 by request. This is a shared storage quota, not a lab
  capacity guarantee. Check the actual quota and accounts already in use.
- **Role assignments:** the limit is 4,000 per subscription. By default each lab
  VM uses two. Granting users access to the lab also uses them.

VM cores are also limited per subscription, and lab VMs need free addresses in
their subnets
([governance guidance](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-guidance-governance-resources)).
Size virtual CPU (vCPU) quota by VM family and region, and size subnet address
space, from the allowed sizes and VM counts. Monitor all these quotas.

### Enterprise integration

| Area | Dependency and responsibilities | Evidence or gap |
| --- | --- | --- |
| Landing zone | Enterprise team supplies subscription and policy scope. Platform sizes labs against quotas. | Subscription model and region support unverified. |
| Identity | Identity team provides groups. Platform assigns lab roles and reviews VM ownership. | Access reviews and removal unverified. |
| Networking | Network team provides address space, private paths, firewall and DNS. | Access design untested. |
| Governance | Governance sets public IP, tag and exception policy. Consumers supply cost owners. | Assignments and exceptions unverified. |
| Monitoring | Lab operations appear in the [activity log](https://learn.microsoft.com/azure/devtest-labs/activity-logs), and [activity log alerts](https://learn.microsoft.com/azure/devtest-labs/create-alerts) can cover events such as VM creation or deletion. | Routing, retention and responders unverified. Lab diagnostic settings and metrics unverified. |

## Technical design and decisions

These are recommendations. They are not accepted decisions or Microsoft
requirements, except where a linked page states product behaviour or Microsoft
advice.

| ID | Requirements | Choice, alternatives and trade-off | Status and owner |
| --- | --- | --- | --- |
| DL-D1 | DL-REQ-001 | Confirm DevTest Labs is still the best fit against the alternatives and record an exit path. | Recommended. Platform architect, authority unverified. |
| DL-D2 | DL-REQ-003, 004 | Set allowed VM sizes and counts, auto-shutdown and expiry. Tighter limits reduce cost and flexibility. Apply expiry only with the safeguards in the warnings. See [policy defaults](#policy-defaults-and-gaps). | Recommended. Platform and finance. |
| DL-D3 | DL-REQ-002, 005 | Disable the public artefact repository, because its code runs on lab VMs. Enable it only after review. Use private repositories with reviewed changes. Prefer a managed identity or GitHub app over a personal access token. | Recommended. Platform and security. |
| DL-D4 | DL-REQ-002 | Use private IPs with Azure Bastion or an approved private path, and restrict inbound traffic. See [inbound access](#inbound-access-dl-d4). This adds network dependencies and cost. | Recommended. Network and security. |
| DL-D5 | DL-REQ-004 | Treat lab VMs as disposable and keep source and data elsewhere. Keep the lab definition, policies, role assignments, network settings and repository connections as code. Keep custom image and formula definitions in source control. Where a VM must be recoverable, arrange Azure Backup, which can [back up lab VMs regularly](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-reference-architecture). | Recommended. Platform and consumer. |
| DL-D6 | DL-REQ-002 | Give consumers the DevTest Labs User role and keep Owner and Contributor to the platform team. Put labs in a dedicated subscription with no other workloads. VM ownership by users still needs guest and network controls. | Recommended. Identity and platform. |
| DL-D7 | DL-REQ-002 | Keep platform-managed keys unless a requirement demands your own. Customer-managed disk keys need two grants to the lab identity: Reader on the disk encryption set and Virtual Machine Contributor on the subscription. The second is broad. The setting applies only to newly created disks ([disk keys](https://learn.microsoft.com/azure/devtest-labs/encrypt-disks-customer-managed-keys)). | Recommended. Security. |
| DL-D8 | DL-REQ-003 | Set lab tags, a subscription budget and budget alerts with a named recipient before users create resources. Budget values are an input. | Recommended. Platform and finance. |
| DL-D9 | DL-REQ-001, 002 | Give lab subnets explicit, filtered outbound access, by default through a central firewall. See [outbound access](#outbound-access-dl-d9). | Recommended. Network and security. |
| DL-D10 | DL-REQ-002, 003 | Keep environments off until their safeguards are in place. See [environments](#environments-dl-d10). | Recommended. Platform and security. |
| DL-D11 | DL-REQ-002 | Hold VM passwords, SSH keys, artefact and template secrets and repository tokens in a managed secret store with restricted access and rotation (GR-002). Allow no shared or embedded passwords. Before you rely on the lab's user key vaults, verify who can read them, their soft-delete behaviour and what lab deletion does to them. | Recommended. Security and platform. |

### Inbound access (DL-D4)

On every lab subnet, set **Enable shared public IP** to disabled and
**Allow public IP creation** to disallow
([lab virtual network](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-configure-vnet)).
Check existing VMs. Microsoft also advises a
[subscription policy preventing public IPs](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-guidance-governance-resources).

The documented lab integration puts
[Azure Bastion in the lab virtual network](https://learn.microsoft.com/azure/devtest-labs/enable-browser-connection-lab-virtual-machines),
new or existing, and its steps include a Bastion public IP address. Follow that
pattern, and exclude that one address by name from the public IP deny policy. A
shared or peered Bastion is unverified with the lab's **Connect via Bastion**
feature (DL-OPEN-006).

To connect, a user needs ownership access to the VM and at least the DevTest
Labs User role in the lab. Azure Bastion also requires
[Reader on the VM, its network interface and the Bastion resource](https://learn.microsoft.com/azure/bastion/bastion-faq).
A peered Bastion also needs Reader on the VM's virtual network. Test with a lab
user account, and add only the missing read grants.

Put a network security group (NSG) on every lab subnet. A default NSG rule
[allows inbound traffic from the whole virtual network](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview),
so add rules above it:

1. Allow RDP and SSH only from the Bastion subnet or the approved private path.
2. Deny other VM-to-VM traffic unless a documented need requires it.
3. Test both. An approved connection succeeds, and a connection from another lab
   VM fails.

### Outbound access (DL-D9)

Do not rely on default outbound access. With API versions released after
31 March 2026, new virtual networks
[default to private subnets](https://learn.microsoft.com/azure/virtual-network/ip-services/default-outbound-access)
without it. Deployments that use earlier API versions, which some Terraform
configurations can, keep the earlier behaviour. Existing virtual networks do not
change.

Set `defaultOutboundAccess = false` on every lab subnet and check it. Existing
VMs must be stopped and deallocated before the change takes effect.

Route outbound traffic through a central firewall or filtering appliance that
sits outside the public IP deny scope. A NAT gateway is an alternative with two
conditions:

- It needs a
  [public IP address or prefix](https://learn.microsoft.com/azure/nat-gateway/faq),
  so give it a named policy exclusion.
- It does not replace filtering. NSG rules
  [take addresses, service tags or application security groups](https://learn.microsoft.com/azure/virtual-network/network-security-groups-overview),
  not host names. Filtering by name needs a separate component.

List the destinations that the lab, artefacts, packages and updates need, and
deny the rest (GR-001). Include the lab's artefact storage account. Name the
owner and cost owner. Test that an artefact applies on a private-IP VM and that
an unlisted destination is blocked.

### Environments (DL-D10)

Keep environments off:

1. For a new lab, set **Public environments** to **Off** on the
   **Basic Settings** tab.
2. For an existing lab, open **Configuration and policies**, then
   **Public environments**, set **Enable Public Environments for this lab** to
   **No** and save.
3. Connect no private template repository.
4. Check as a lab user that **My environments** offers no template.

Offer environments only when all of these are in place:

- least-privilege roles for the lab identity
- an agreed user role on environment resource groups
- allowed resource types and public IP rules enforced by policy
- review of every template change

By default, lab users get the Reader role in environments they create. A lab
setting can raise this to Contributor. VMs in environments do not support
auto-shutdown. Lab limits on VMs per user, premium VMs per user and premium
disks per user are not enforced on them
([environments](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-create-environment-from-arm)).

### Policy defaults and gaps

Set these before onboarding. Values are inputs from the adopting organisation
([lab policies](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-set-lab-policy)).

| Policy | Default | Set |
| --- | --- | --- |
| Allowed virtual machine sizes | All sizes | Selected sizes |
| Virtual machines per user, and per lab | Both Off, including premium disk limits | On, with limits |
| Auto-shutdown schedule | Off | On, with time and time zone |
| Auto shutdown policy | **User sets a schedule and can opt out** | One of the two options below |

- Pick **User has no control over the schedule set by lab administrator** when
  the platform must bound running hours.
- Pick **User sets a schedule and cannot opt out** when users need their own
  shutdown time.

Changes to the auto shutdown policy apply only to new lab VMs, so check existing
VMs after any change. The auto-shutdown schedule applies to all lab VMs by
default, and the auto shutdown policy decides whether users can override it.

Other gaps:

- VM count policies do not limit machines created by environments from Resource
  Manager templates
  ([governance guidance](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-guidance-governance-resources)).
  Review templates and set subscription budgets.
- Lab-level tags pass to resources the lab creates, but a new tag reaches only
  new resources. Existing ones need a script. Billing tag inheritance may be
  needed for environments and can change reporting for other resources in the
  subscription. Lab users need an extra permission to see their costs
  ([cost management](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-configure-cost-management)).
- Repository personal access tokens expire and need renewal in the labs that use
  them
  ([enterprise reference architecture](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-reference-architecture)).

### Public and shared IP variant

Do not offer this variant without an approved exception, owner, review date and
expiry date.

The Basic load balancer and Basic SKU public IP addresses were retired on
30 September 2025. This affects public and shared IP VMs, not private-IP VMs.
Microsoft's
[Standard load balancer page](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-standard-load-balancer)
still calls the DevTest Labs changes for Standard SKUs preview. The same page
expected their rollout to finish by 31 March 2025. Current preview status is
unverified (DL-OPEN-002).

With Standard SKUs, you must create an NSG that allows the inbound connection:

- Allow only named source address ranges and the required ports.
- Never allow any source to reach RDP or SSH.
- Test that a connection from outside the named ranges fails.

## Security and threat model

Assets include lab VMs, data copied to them, repository credentials, artefacts
and the lab identity. A formal threat model and risk acceptance are missing.

| Risk | Requirements and controls | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- | --- |
| DL-T1: an unpatched or exposed lab VM becomes an entry point or sends data out | DL-REQ-002, GR-001 | DL-D4, DL-D9. Assign patching and segment lab networks. Security and consumers. | Path tests not run. Guest compromise remains. |
| DL-T2: a malicious artefact runs on many VMs | DL-REQ-002, 005 | DL-D3. Restrict repository writes and review changes. Platform. | Review evidence absent. Trusted contributor misuse remains. |
| DL-T3: production data is copied into a lab | DL-REQ-002, 004 | Define and check a data rule. Data owner and consumers. | No check exists. Manual copying remains possible. |
| DL-T4: uncontrolled creation exhausts budget or quota | DL-REQ-003, GR-003 | DL-D2, DL-D8. Budgets and quota monitoring. Platform and finance. | Tests not run. Template-created machines bypass VM count policy. |
| DL-T5: a deleted, expired or corrupted lab or VM loses work | DL-REQ-004 | DL-D2, DL-D5. Expiry notice and export. Restrict deletion and storage account access. Platform. | Restore test not run. Permanent loss remains possible. |
| DL-T6: an environment template uses the lab identity to create resources outside lab network, access or cost controls, or to change other VMs | DL-REQ-002, 003, GR-001 | DL-D6, DL-D10. Review the identity's role assignments regularly, including any DL-D7 grant. Platform and security. | Denied-deployment tests not run. Misuse within allowed types remains. |
| DL-T7: a VM password, key or repository token is shared or exposed | DL-REQ-002, GR-002 | DL-D11. Rotate and revoke. Security. | Rotation untested. Secrets copied into a VM remain exposed to its owner. |

Minimum TLS settings and private endpoint support for the lab, its storage
account and key vaults are unverified.

## Pattern selection

| Requirements | Pattern and readiness | Fit and gap |
| --- | --- | --- |
| DL-REQ-001–006 | [DevTest Labs shutdown pattern](../../patterns/compute/devtestlabs-standard.md) (guidance, offline example only). See the [compute index](../../patterns/compute/README.md). | Configures a lab shutdown schedule by default, with an optional `new_lab` input for a lab, network, policies and disposable Linux VM. The `new_lab` path had a direct Azure apply on 2026-12-15. |

## Well-Architected Framework and evidence

This is a platform assessment only, not certification. Nothing was found for
DevTest Labs on these:

- a service-specific reliability guide
- availability zone behaviour or region failover
- a service level agreement (SLA)
- a recovery point objective (RPO) or recovery time objective (RTO)

| Pillar | Requirements and decisions | Trade-off and evidence gap |
| --- | --- | --- |
| Reliability | DL-REQ-004, DL-D5 | Rebuild from code, base images and templates is preferred to recovery. No rebuild test. |
| Security | DL-REQ-002, DL-D3, D4, D6, D7, D9–D11 | Private access and filtered outbound traffic add dependencies. Threat and path tests missing. |
| Cost Optimization | DL-REQ-003, DL-D2, D8 | See cost drivers below. Service charge and prices are unverified. |
| Operational Excellence | DL-REQ-005, DL-D3 | Token renewal, inactive labs and artefact upkeep need runbooks. |
| Performance Efficiency | DL-REQ-001, DL-D2 | Choose sizes from measured build and test needs. No profile supplied. |

### Cost drivers

The split below is an expectation to check against current pricing pages. It is
**unverified** (DL-OPEN-003). Do not assume auto-shutdown stops all VM spend.

| Driver | Expected behaviour | Choice and cost owner |
| --- | --- | --- |
| VM compute | Usage-based on running hours. | Sizes, counts and shutdown. Consumer. |
| VM disks | Continues while a VM is shut down, until deleted. | Disk types and deletion. Consumer. |
| Azure Bastion | May be a standing charge. | Tier and sharing are adopter choices. Network. |
| Outbound path and public IP or load balancer variant | Standing and usage-based parts. | DL-D9 option and exceptions. Network. |
| Azure Backup | Continues while backup data is kept. | Whether to back up is an adopter choice. Consumer. |
| Environment resources | Depends on each template. | DL-D10 allowed types. Consumer. |
| Lab storage and log retention | Usage-based. | Retention period is an input. Platform. |

## Operating model and consumer lifecycle

Roles are recommended, not accepted.

| Activity | Platform | Consumer or dependency | Evidence and action |
| --- | --- | --- | --- |
| Onboarding | Agree owner, cost allocation, users, sizes and access path. Run denied-access tests. | Supply users, usage and data classification. | Intake unverified. |
| Operations | Watch quotas, cost, alerts and token expiry. Review inactive labs and expired VMs. | Patch and secure own VMs. Shut down unused machines. | Rehearse the [shutdown procedure](../../runbooks/devtest-labs-operations.md). Full lab recovery, token, patch and deletion procedures and targets remain open. |
| Change | Test policy, repository and network changes. Auto shutdown policy changes and new tags do not reach existing resources. | Test builds against new base images and artefacts. | Test evidence absent. |
| Exceptions | Record scope, risk, compensating controls, approver and expiry. | Risk owner accepts explicitly. | None evidenced. |
| User removal | Remove lab access, then find and remove the user's role assignments on VMs and environment resource groups. Reassign or delete their machines and rotate shared access. Inspect and remove the user's key vault. | Hand over needed work and secrets. | Users are Owner of VMs they create. Procedure untested. |
| Lab retirement | Follow the checklist below. | Export work before deletion. | Deletion is permanent. Procedure unverified. |

Deleting a VM does not delete the VM's key vault in the lab's resource group
([delete a lab or VM](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-delete-lab-vm)).
Include leftover key vaults in user removal and lab retirement.

Lab retirement checklist:

1. Confirm needed work is exported or preserved.
2. Delete environments and VMs. Decide what happens to backup items and the
   backup vault, following the retention rule.
3. Remove the lab identity's role assignments. Include any DL-D7 grants: Reader
   on the disk encryption set and Virtual Machine Contributor on the
   subscription.
4. Revoke repository tokens and app access, and remove stored secrets.
5. Delete the lab, then check its resource group for what remains, including key
   vaults.
6. Remove Bastion, network, outbound and public IP resources that only this lab
   used, and its policy assignments, exclusions and budgets.
7. Check a later bill for charges that continue.

## Deployment and guardrails

### Build checklist

Do these in order. Do not invite users until step 10 passes. The offline
[DevTest Labs example](../../../infra/terraform/examples/devtest-labs/README.md)
covers only the shutdown schedule and optional `new_lab` inputs, and is untested
in Azure. The remaining setup steps below are not automated here.

1. Record the DL-D1 decision, owners, cost owner, user list, data
   classification and limit values. Done when each has a named owner.
2. Prepare a dedicated subscription. Confirm the offer suits every user and the
   [quotas](#capacity-limits) are enough. Assign the public IP deny policy with
   named exclusions. Done when a test public IP is denied.
3. Build the lab network: subnets with `defaultOutboundAccess = false`, NSG
   rules, the filtered outbound route and Azure Bastion. Done when the subnet
   settings and rules match DL-D4 and DL-D9.
4. Create the lab with **Public environments** set to **Off**. Done when the
   setting reads **No** on the existing-lab page.
5. Add your network to the lab. DevTest Labs
   [creates a virtual network for each lab](https://learn.microsoft.com/azure/devtest-labs/devtest-lab-configure-vnet),
   so remove that one. Disable shared and separate public IPs, and turn
   **Connect via Bastion** on. Done when only your subnet allows VM creation.
6. Assign platform roles. Disable the public artefact repository and connect
   reviewed private artefact repositories. Done when only approved repositories
   are enabled.
7. Set the [lab policies](#policy-defaults-and-gaps). Done when each shows the
   agreed value.
8. Set lab tags, the budget, budget alerts and activity log alerts. Done when
   each alert has a named recipient.
9. Add one test user with the DevTest Labs User role.
10. Run the [validation checklist](#validation-checklist) with that user. Done
    when every allowed action works and every denied action fails.
11. Add the remaining users.

### Implementation status

| Requirements | Pattern and component | Root and dependencies | Status and owner |
| --- | --- | --- | --- |
| DL-REQ-001–006 | A lab profile and example are available for offline review. Microsoft documents the lab resource for the [AzAPI provider](https://learn.microsoft.com/azure/templates/microsoft.devtestlab/labs). | The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md) is a composition location, not a verified lab root. | No deployment evidence. Engineering. |

The [DevTest Labs module](../../../infra/terraform/modules/compute/devtest-labs/README.md)
uses the `azurerm` 4.81.0 provider (Azure Verified Module status remains
unverified). Check the
[AVM index](https://azure.github.io/Azure-Verified-Modules/indexes/terraform/tf-resource-modules/)
before expanding it).

This repository has no control for DevTest Labs resources.

| Requirement and guardrail | Checkov | OPA and unit tests | Azure Policy and assignment | Coverage and owner |
| --- | --- | --- | --- | --- |
| DL-REQ-002, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | None for lab resources. | None. | No repository definition. Live assignment unverified. | Manual review of public IPs and paths. Network and policy. |
| DL-REQ-002, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | None for lab resources. | None. | No repository definition. Live assignment unverified. | Manual review of keys and transport. Security. |
| DL-REQ-003, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | None for lab resources. | None. | No repository definition. Live assignment unverified. | Check tags on lab-created resources. Governance. |

Manual review is not an implemented control.

## Current guardrail applicability

GR-004–012 apply to the service scope below, including its external dependencies.
Trace DL-REQ-001–006 through the [devtest-labs standard](../../standards/devtest-labs.md) and the scoped operating assets identified above.
The rows identify required outcomes, not completed tests or new policy enforcement.
Use the [coverage register](../../standards/all-resources/coverage.yaml) to identify partial automated checks.
The service owner must retain dated evidence for each applicable outcome. No blanket exemption is assumed.

| Guardrail | Service outcome and trace | Evidence still required and owner |
| --- | --- | --- |
| [GR-004 Identity and authentication](../../standards/all-resources/GR-004-identity-and-authentication.md) | Verify users, lab identity and connection owners. DL-REQ-001–006. | Allowed and denied identity tests. Identity and service owners. |
| [GR-005 Least privilege](../../standards/all-resources/GR-005-least-privilege.md) | Separate template deployment, VM ownership and lab administration. DL-REQ-001–006. | Effective grants and denied cross-scope actions. Identity and security owners. |
| [GR-006 Secrets and keys](../../standards/all-resources/GR-006-secrets-and-keys.md) | Protect repository tokens, SSH keys and lab secret stores. DL-REQ-001–006. | Secret exposure, rotation and recovery checks. Security and credential owners. |
| [GR-007 Security logs](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | Verify shutdown, failed deployment and cost alerts. DL-REQ-001–006. | Event arrival, alert receipt and retention checks. Operations and security owners. |
| [GR-008 Recovery](../../standards/all-resources/GR-008-backup-and-recoverability.md) | Authorise disposable-data loss and verify any retained data recovery. DL-REQ-001–006. | Measured restore or reconciliation results. Service and recovery owners. |
| [GR-009 Secure configuration](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | Review image, artefact and template provenance and guest patching. DL-REQ-001–006. | Supported configuration and vulnerability review. Engineering and service owners. |
| [GR-010 Approved locations](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | Approve lab, artefact, log and recovery locations. DL-REQ-001–006. | Approved location and data-flow record. Data and service owners. |
| [GR-011 Release integrity](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | Review exact lab policies, network settings and destructive changes. DL-REQ-001–006. | Reviewed revision, preview and rollback or forward-recovery evidence. Release and service owners. |
| [GR-012 Drift and evidence](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | Inspect effective public paths, count limits, schedules and policy drift. DL-REQ-001–006. | Readback comparison and disposition of stale evidence. Operations and governance owners. |

## Promotion gates and acceptance

Suggested gates need agreement with the repository owner. All remain open.

| Gate | Evidence needed | Reviewers and outcome |
| --- | --- | --- |
| Design | Sources, contract, requirements and gaps reviewed. | Platform architect and service owner: unverified. |
| Architecture approval | Threat model, trade-offs, exceptions and responsibilities accepted. | Architecture, security and operations: no evidence. |
| Deployable | Pattern, root, versions, control tests and runbooks verified. | Engineering and security: no evidence. |
| Environment verification | Actual policies, roles, public IP exposure and deletion procedure checked. | Environment owner: unverified. |

## Validation checklist

- [ ] Confirm service status and fit against alternatives.
- [ ] Verify shared and separate public IPs are off on every lab subnet and on
      existing VMs, or an exception exists.
- [ ] Test that a lab user cannot create a public IP and that the approved
      access path still works.
- [ ] Test that RDP and SSH from another lab VM or an unapproved source fail.
- [ ] Test an artefact on a private-IP VM and a blocked outbound destination.
- [ ] Check `defaultOutboundAccess = false` on every lab subnet.
- [ ] Verify size, count, shutdown and expiry settings, including existing VMs.
- [ ] Test that a lab user cannot turn off auto-shutdown on a new VM.
- [ ] Verify a lab user is offered no environment template and cannot deploy
      one, unless DL-D10 is met.
- [ ] Verify only approved repositories are enabled.
- [ ] Test allowed and denied access and cost allocation.
- [ ] Rebuild a lab from its code and definitions. Restore where required.
- [ ] Exercise user removal and lab retirement, including key vault clean-up.

## Open items

| ID | Related IDs | Gap and action | Owner | Status |
| --- | --- | --- | --- | --- |
| DL-OPEN-001 | DL-D1 | Decide whether to adopt and set a date to re-check service status. | Platform owner | Open |
| DL-OPEN-002 | DL-D4 | Verify access paths and Standard SKU preview status. | Network and security owners | Open |
| DL-OPEN-003 | DL-REQ-001, 003 | Confirm region availability, resource group limit, service charge and cost driver behaviour. | Evidence verifier and platform | Open |
| DL-OPEN-004 | DL-REQ-002 | Verify TLS settings, private endpoint support and diagnostic settings. | Evidence verifier and security | Open |
| DL-OPEN-005 | DL-REQ-006 | Assess module options and control coverage. | Engineering and policy owners | Open |
| DL-OPEN-006 | DL-D2, D4, D11 | Verify whether an expiry date can be changed, and whether a shared or peered Bastion works with **Connect via Bastion**. Test that the public IP deny policy does not block lab creation. Verify key vault access, soft delete and what lab deletion does to the vaults. | Evidence verifier and platform | Open |

## Related artefacts and sources

See DL-SRC-001–003, the
[compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md),
[compute patterns](../../patterns/compute/README.md) and the
[diagram standard](../../diagrams/README.md).
