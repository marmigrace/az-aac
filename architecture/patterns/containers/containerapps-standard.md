---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Standard serverless containers with Azure Container Apps

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance only, no Terraform yet; no policy-as-code or tests exist |
| Version | 0.1 |
| Domain | Containers |
| Owner | Container platform owner (recommended role; not appointed) |
| Last reviewed | Unverified; written 2026-12-08 from a facts file, sources not opened by the author. Review findings applied 2026-12-08 |

"Standard" in the pattern name means the default way to do this. It is not a
Container Apps plan or tier.

**Not ready to build from.** Three things must be verified first: private name
resolution for the internal environment, subnet sizing, and the outbound
destinations the platform needs.

## Purpose and selection

Run containers on a managed serverless platform inside a private network. An
[environment is the boundary around a group of apps and jobs](https://learn.microsoft.com/azure/container-apps/environment).
The pattern does not include application code, image builds or data stores.
Service choice is in the
[compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md);
platform context is in the
[Container Apps platform reference architecture](../../reference-architectures/containers/azure-container-apps-platform.md).

| Requirement and source | Recommended decision | Alternative or trade-off |
| --- | --- | --- |
| Controlled network paths, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Internal environment in your own virtual network, public network access disabled, with a recorded GR-001 exception for not using a private endpoint | Private endpoint variant, or public ingress with a recorded exception. |
| Identity and encryption, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Managed identity, Key Vault references, no plain HTTP and peer-to-peer encryption | Clients or targets without identity support need an approved fallback. |
| Zone resilience; design recommendation | Zone redundancy on, at least two minimum replicas for production apps | Standing cost for every production app. |
| Cost metadata, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Its four tag keys on taggable resources | Operators supply approved values. |

### When to use

Use it for HTTP services, background workers and jobs in containers, where the
team does not need to operate Kubernetes.

### When not to use

| Unsuitable situation | Why not | Use instead |
| --- | --- | --- |
| A Kubernetes interface or controls are needed | Different service contract; design recommendation | [Private AKS](private-aks.md) |
| HTTP requests longer than 240 seconds, without premium ingress | [Requests time out after 240 seconds by default](https://learn.microsoft.com/azure/container-apps/ingress-overview). [Premium ingress allows an idle request timeout of up to 30 minutes](https://learn.microsoft.com/azure/container-apps/ingress-environment-configuration); it is reported to need a dedicated workload profile with at least two nodes, billed at that profile's rate (unverified) | Make the work asynchronous, assess premium ingress, or choose other compute |
| Local state that must survive a restart | [Ephemeral storage is deleted when the container or replica shuts down](https://learn.microsoft.com/azure/reliability/reliability-container-apps) | External data store |
| Scaling by making a replica bigger on demand | [Vertical scaling is not supported](https://learn.microsoft.com/azure/container-apps/scale-app) | Scale out, or choose other compute |
| One deployment that survives a regional outage | [Container Apps is a single-region service](https://learn.microsoft.com/azure/reliability/reliability-container-apps) | Environments in more than one region |

### Use cases

Illustrative, none tested:

- An internal API called by other applications in the private network.
- A worker or scheduled job that processes queued items.

## Data loss and irreversible choices

Settle these before creating an environment. Changing a fixed choice means
creating a new environment and moving the apps (design recommendation: review
every plan for replacement).

| Fixed after creation | Source |
| --- | --- |
| Zone redundancy | [Cannot be changed](https://learn.microsoft.com/azure/reliability/reliability-container-apps) |
| Network type: default Azure network or your own virtual network | [Cannot be changed](https://learn.microsoft.com/azure/container-apps/networking) |
| Accessibility level: internal or external | [Cannot be changed](https://learn.microsoft.com/azure/container-apps/ingress-overview) |
| Subnet size | [Cannot be modified](https://learn.microsoft.com/azure/container-apps/custom-virtual-networks) |

**Subnet sizing (blocking gap).** Collect these inputs before choosing a size:
peak replicas, extra revisions running during a rollout, dedicated workload
profile nodes, expected growth and reserved addresses. How many addresses each
one uses is unverified. Do not create the environment until the network owner
has checked this on Microsoft Learn. An undersized subnet means a new
environment.

**Automatic deletion.**
[Environments that stay idle or blocked for more than 90 days are deleted automatically](https://learn.microsoft.com/azure/container-apps/environment).
[A virtual network or Azure Policy configuration that blocks infrastructure updates counts](https://learn.microsoft.com/azure/container-apps/environment).
Test new network rules and policy assignments against an environment, and act
on its health warnings. What counts as idle is unverified, so treat a standby or
rarely used environment as at risk: keep it in code and be ready to rebuild it.

**No backup.**
[The service has no built-in backup of applications or data](https://learn.microsoft.com/azure/reliability/reliability-container-apps).
Keep configuration in code and data outside the environment.

### Other traps

- [An app with ingress disabled and no `minReplicas` or custom scale rule scales to zero and cannot start again](https://learn.microsoft.com/azure/container-apps/scale-app).
- [The virtual network cannot be moved to another resource group or subscription while an environment uses it](https://learn.microsoft.com/azure/container-apps/custom-virtual-networks).
- [A custom network gets a platform-managed resource group that must not be modified](https://learn.microsoft.com/azure/container-apps/custom-virtual-networks).

**Retirements.** Azure Advisor's retirement list includes
[Service Connector on Container Apps](https://learn.microsoft.com/azure/advisor/advisor-how-to-use-service-upgrade-retirement-recommendations)
and
[Container Apps add-ons (public preview)](https://learn.microsoft.com/azure/advisor/advisor-how-to-use-service-upgrade-retirement-recommendations).
Their retirement dates are unverified; do not design on either. The list may be
incomplete.
[Consumption-only environments are legacy](https://learn.microsoft.com/azure/container-apps/environment);
no retirement date is verified.

## Logical diagram

**Standard serverless containers, logical view.** Maturity: guidance; not
deployed. Version 0.1, 2026-12-08; owner as above.
[Editable Mermaid source](../../diagrams/containerapps-standard-logical.mmd).

```mermaid
flowchart LR
  client["External: client in a private network"]
  operator["External: operator or deployment pipeline"]
  dns["External: private DNS for app names, design unverified"]
  subgraph vnet["Virtual network"]
    subgraph subnet["External: delegated Microsoft.App/environments subnet with network security group"]
      env["Not in code: internal, zone redundant workload profiles environment"]
      app["Apps and jobs"]
      host["Container Apps runtime"]
    end
  end
  registry["External: private Azure Container Registry"]
  vault["External: Azure Key Vault"]
  identity["External: managed identities and role assignments"]
  egress["External: approved egress, filtering firewall by user-defined routes where restriction is required"]
  logs["External: Log Analytics or Azure Monitor"]
  client -->|"resolve app name"| dns
  client -->|"HTTPS to internal address"| env
  operator -->|"manage"| env
  env -->|"hosts"| host
  host -->|"starts"| app
  host -->|"pull image with assigned identity"| registry
  app -->|"read secret reference"| vault
  host -->|"use pull identity"| identity
  app -->|"outbound"| egress
  env -->|"logs"| logs
  classDef notincode stroke-width:4px
  classDef external stroke-width:1px,stroke-dasharray:5 5
  class env,app,host notincode
  class client,operator,dns,registry,vault,identity,egress,logs external
```

Legend: "Not in code" is within the recommended component and is not in source.
"External" is supplied by someone else. Subgraphs mark network boundaries.

Text description: a private client resolves an app name through private DNS and
reaches apps in an internal environment placed in a delegated subnet. The runtime pulls images using the configured identity. Apps consume
secret references and send outbound traffic
through the approved egress path. DNS, the registry, vault, identities, egress
and log destination are external.

| Component | Azure choice | What it does | Required or optional | Owner role |
| --- | --- | --- | --- | --- |
| Environment | Workload profiles, internal, zone redundant | Boundary for apps and jobs | Required | Container platform |
| Apps and jobs | Container Apps | Run consumer images | Required | Consumer team |
| Subnet | Delegated virtual network subnet with a network security group | Hosts the environment | Required | Network owner |
| Private name resolution | Private DNS; design unverified | Lets private clients find apps | Required | DNS owner |
| Registry | Private Azure Container Registry | Supplies images | Required by this pattern | Registry owner |
| Secret store | Azure Key Vault | Holds secrets | Required if apps use secrets | Security and consumer |
| Log destination | Log Analytics or Azure Monitor | Stores logs | Required by this pattern | Operations owner |

| From | To | Interaction | Protocol and identity |
| --- | --- | --- | --- |
| Client | App ingress | Request | HTTPS; client authentication not designed |
| App | Registry | Pull image | Managed identity |
| App | Key Vault | Read referenced secret | Managed identity |
| Operator | Environment | Configure and deploy | Management plane; roles not designed |

## Assumptions, dependencies and constraints

- [Workload profiles environments are the default](https://learn.microsoft.com/azure/container-apps/environment).
- [The default Azure network is publicly accessible from the internet](https://learn.microsoft.com/azure/container-apps/networking).
- [Internal environments have no public endpoint](https://learn.microsoft.com/azure/container-apps/networking),
  and [the internal setting needs an infrastructure subnet](https://learn.microsoft.com/azure/templates/microsoft.app/managedenvironments).
- [A workload profiles subnet must be delegated to `Microsoft.App/environments`](https://learn.microsoft.com/azure/container-apps/custom-virtual-networks).
- [Workload profiles environments support user-defined routes, NAT gateway egress and private endpoints, with a minimum `/27` subnet](https://learn.microsoft.com/azure/container-apps/networking).
  The minimum is not a sizing recommendation.
- [On an internal environment, ingress limited to the environment also hides the app from the rest of the virtual network](https://learn.microsoft.com/azure/container-apps/ingress-overview).
- [Default quotas vary by subscription age, type and usage](https://learn.microsoft.com/azure/container-apps/quotas).
  Check them before production.
- Region and workload profile availability are unverified.

**Private name resolution (blocking gap).** Candidate design, unverified: a
private DNS zone for the environment's default domain, with records that point
to the environment's static IP address, linked to client networks and forwarded
from on premises. Check it on Microsoft Learn before building. Without a
working design, clients cannot reach apps by name.

**Outbound dependencies (blocking gap).** The destinations the platform needs
are not listed here and are unverified. The network owner must get them from
Microsoft Learn before writing firewall, route or network security group rules.
Check environment health after every rule change.

| Dependency | Provided by / owner | Constraint and verification |
| --- | --- | --- |
| Virtual network and delegated subnet | Network owner | Size from the inputs above; test routes. |
| Private name resolution | DNS owner | Test from every client network. |
| Egress path and network security group | Network owner | Confirm they do not block platform updates. |
| Registry and release process | Registry and release owners | See [private ACR](private-acr.md); test the pull path and identity. |
| Key Vault | Security owner | See [private Key Vault](../security/private-key-vault.md). |
| Log destination | Operations owner | Retention and access are inputs. |

## Golden component and parameters

| Field | Value |
| --- | --- |
| Implementation status | Guidance only, no Terraform yet |
| Terraform component | Gap; no Container Apps module exists |
| Version or revision | Gap: no code |
| Preconfigured baseline | Recommended, not in code: workload profiles; own virtual network; internal; public network access disabled; zone redundant; network security group on the subnet; plain HTTP refused on every app; peer-to-peer encryption on; managed identity; at least two minimum replicas for production apps; images deployed by digest; logs stored; GR-003 tags |

The environment type is `Microsoft.App/managedEnvironments`, which
[Terraform can create with AzAPI](https://learn.microsoft.com/azure/templates/microsoft.app/managedenvironments).
[An Azure Verified Module exists](https://learn.microsoft.com/azure/templates/microsoft.app/managedenvironments).
Its version and the resource types it creates have not been checked. Check
both before writing policy controls.

### Deployment entrypoint

Gap for every field: root configuration or deployment mechanism, prerequisites, state and migration, deployment steps and
verification evidence. Nothing has been run. Parameter types, defaults and
validation below are not designed.

| Parameter | Type and default | Allowed values / constraints | Required operator input and reason |
| --- | --- | --- | --- |
| Name, location, resource group, tags | Required | Not designed | Placement and cost allocation |
| Infrastructure subnet | Required | Delegated; size fixed after creation | Growth and network design |
| Public network access | Recommended: disabled | Behaviour with an internal environment unverified | GR-001 |
| Workload profiles | Consumption unless measured need | [Consumption, Dedicated or Flex](https://learn.microsoft.com/azure/container-apps/workload-profiles-overview) | Size and isolation needs |
| Minimum and maximum replicas | Production: minimum at least 2 (recommended); maximum not chosen | [Default maximum 10, configurable to 1,000](https://learn.microsoft.com/azure/container-apps/scale-app) | Load, resilience and quota |
| Image reference | Required | Digest, per ADR-0002 | Release record |
| Pull identity and registry | Required | Managed identity | GR-002 |
| Log destination | Required | Log Analytics or Azure Monitor | Operations |
| Maintenance window | No value chosen | Support and charge to check | Change control |

[The Consumption profile offers 0.25 to 4 vCPU and 0.5 to 8 GiB per replica](https://learn.microsoft.com/azure/container-apps/workload-profiles-overview).
[The Flexible (Flex) profile is in preview](https://learn.microsoft.com/azure/container-apps/workload-profiles-overview);
do not use it in the baseline. It is reported to need at least a `/25` subnet
and not to scale to zero (unverified; no quote recorded). Check this before
sizing a subnet that might use it.

Non-production apps may use fewer than two minimum replicas, including zero,
where zone resilience is not needed (design recommendation; mind the scale to
zero trap above). No outputs exist in code. A change to the baseline above needs
architecture review.

## Implementation variants

Zone redundancy
[needs the environment in a virtual network in a region with availability zones](https://learn.microsoft.com/azure/reliability/reliability-container-apps),
and [at least two minimum replicas to spread an app across zones](https://learn.microsoft.com/azure/reliability/reliability-container-apps).
[It adds no charge beyond standard pricing](https://learn.microsoft.com/azure/reliability/reliability-container-apps),
although the extra replicas are billed (design assumption).

| Variant | When it fits | Zone failure and recovery behaviour | Status and impact |
| --- | --- | --- | --- |
| Baseline: internal environment | Clients are in connected private networks | Spread across zones when configured as above; no regional recovery | Guidance only; needs a GR-001 exception |
| Private endpoint | Clients need Private Link access | Same zone conditions | Guidance only. [Needs public network access disabled](https://learn.microsoft.com/azure/container-apps/networking), [a workload profiles environment](https://learn.microsoft.com/azure/container-apps/how-to-use-private-endpoint), and adds a charge. See the [Private Link pattern](../networking/privatelink-standard.md) for endpoint and DNS behaviour |
| Public ingress | Justified internet access | Same zone conditions | GR-001 exception; edge protection not designed |
| Multiple regions | Must survive a regional outage | Separate environment per region | Not designed: routing, data, failover and protection of a standby from idle deletion |

GR-001 makes private endpoints the default for services that support them. The
internal baseline does not use one, so record a GR-001 exception (reason,
compensating controls, approver and review date) until the guardrail owner
rules that internal ingress satisfies the guardrail. Decide before creating the
environment, because the accessibility level cannot change.

## Design considerations

| Domain | Consideration, trade-off or gap |
| --- | --- |
| Reliability | [The availability SLA depends on the scale rules set on apps](https://learn.microsoft.com/azure/reliability/reliability-container-apps). [Replica counts are a target, not a guarantee](https://learn.microsoft.com/azure/container-apps/scale-app). Define health probes for each app (behaviour unverified). SLA percentages are unverified. |
| Security | [Several built-in roles, including Operator roles, can read secret values](https://learn.microsoft.com/azure/container-apps/manage-secrets). Review role permissions. [Permission to start a job is permission to use its secrets and identities](https://learn.microsoft.com/azure/container-apps/manage-secrets). Treat permission to update an app or open a console in it the same way (design recommendation). |
| Cost Optimization | [Consumption bills allocated resources per second](https://learn.microsoft.com/azure/container-apps/billing). [Private endpoints and planned maintenance add a Dedicated Plan Management charge on any plan](https://learn.microsoft.com/azure/container-apps/billing). [A custom virtual network adds billed managed resources](https://learn.microsoft.com/azure/container-apps/custom-virtual-networks). Two minimum replicas give each production app a standing cost. Also estimate log ingestion, the egress device and the private registry. Request charges, Dedicated profile instance charges and prices are unverified. |
| Operational Excellence | [Log storage can be disabled](https://learn.microsoft.com/azure/container-apps/log-options); keep it on. [The Application Insights auto-instrumentation agent is not supported](https://learn.microsoft.com/azure/container-apps/observability), so instrument code with SDKs. |
| Performance Efficiency | Load test scale rules, replica limits and quotas. |
| Identity | [Pull from a private registry with a managed identity](https://learn.microsoft.com/azure/container-apps/managed-identity). [Hide identities used only for pull, scale rules or secrets from application code](https://learn.microsoft.com/azure/container-apps/managed-identity). Recommended: a user-assigned identity per app or trust boundary, with pull-only and secret-read-only roles at the narrowest scope. For ACR's RBAC-only mode use `AcrPull`. For an ABAC-enabled registry use `Container Registry Repository Reader` with a repository condition if access is restricted. [ACR repository permissions](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-abac-repository-permissions). Check the vault's permission model before choosing its secret-read role. |
| Network | [HTTPS ingress uses TLS 1.2 or 1.3, terminated at the ingress point](https://learn.microsoft.com/azure/container-apps/ingress-overview). Refuse plain HTTP on every app (`allowInsecure` set to `false`; setting behaviour unverified). Allow TCP ingress or extra ports only with application TLS or a recorded exception. [Peer-to-peer encryption inside the environment is off by default](https://learn.microsoft.com/azure/container-apps/ingress-environment-configuration); turn it on for GR-002 and test the performance effect. |
| Egress | Put a network security group on the subnet. Where destinations must be restricted, send traffic by user-defined routes to a filtering firewall. Do not rely on a NAT gateway to filter destinations; treat it only as a fixed source address (unverified). |
| Data | [Use Key Vault references rather than direct secret values in production](https://learn.microsoft.com/azure/container-apps/manage-secrets). Encryption at rest for platform data and secrets, and any customer-managed key option, are unverified. |
| Operations | [An unversioned Key Vault reference picks up a new version within 30 minutes](https://learn.microsoft.com/azure/container-apps/manage-secrets) and restarts revisions that use it in environment variables. |

Recommended: use separate environments for production and non-production, and
where [apps must not share compute or teams must be isolated](https://learn.microsoft.com/azure/container-apps/environment).

## Security and threat model

Assets are images, secrets, identities, application data, network paths and
environment configuration. No formal threat model or risk acceptance exists.
Owners are recommended roles, not appointed. The ACA-TH identifiers are the
candidate threats in the
[reference architecture](../../reference-architectures/containers/azure-container-apps-platform.md).

| Risk | Recommended mitigation and owner | Test and residual risk |
| --- | --- | --- |
| CAS-RISK-001 (ACA-TH-001): unauthorised management or tenant access | Limit who can write apps, start jobs or open a console; separate environments; identity and security owners. | Test denials. A permitted operator can use app identities and secrets. |
| CAS-RISK-002 (ACA-TH-002): unintended ingress or egress | Internal environment, network security group, filtered egress where required; network owner. | Reachability and denial tests. Allowed destinations remain a path out. |
| CAS-RISK-003 (ACA-TH-003): compromised image or pull identity | Deploy by digest per ADR-0002 and limit the pull identity; release and security owners. | Test the pull path. A digest does not establish trust. |
| CAS-RISK-004 (ACA-TH-004): secret disclosure or service disruption | Key Vault references, narrow roles, stored logs and a tested rebuild; security and operations owners. | Test secret access and recovery. Application code can read its own secrets. |

## Requirement inheritance

This pattern does not yet record how it meets each line of a resource
standard. This is a gap. The table in Purpose and selection lists recommended
needs, not registered requirements.

## Guardrail lifecycle mapping

| Guardrail and requirement | Checkov check and evidence | OPA policy and unit tests | Azure Policy definition, assignment and effect | Status, gaps and owner |
| --- | --- | --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md): internal with recorded exception, or private endpoint; public network access disabled; restrictive rules | Missing | Policy and tests missing | No repository definition or assignment | Gap; network and policy owners |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md): encrypted transport, no plain HTTP and managed identity | Missing | Policy and tests missing | No repository definition or assignment | Gap; security and policy owners |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): four required tags | Missing | Policy and tests missing | No repository definition or assignment | Gap; governance and policy owners |

No check runs at any stage. Runtime compliance, drift monitoring and exception
handling are not set up; follow each guardrail's exception rules.

## Tests and validation

| Requirement or control | Recommended test and expected result | Evidence / status | Owner |
| --- | --- | --- | --- |
| Name resolution | Every client network resolves app names to the internal address | Not run | DNS owner |
| Network exposure | Private client succeeds; internet client cannot connect | Not run | Network owner |
| Transport | A plain HTTP request is not served | Not run | Security owner |
| Egress | Allowed destinations work, others fail where filtering is required, environment stays healthy | Not run | Network owner |
| Identity | Image pull and secret read work without passwords; other identities are denied | Not run | Security owner |
| Release and rollback | The running image matches the recorded digest; the previous release can be restored | Not run | Release owner |
| Logging | App and platform logs arrive at the destination | Not run | Operations owner |
| Scaling | App without ingress starts again after idle; load stays within quota | Not run | Consumer and platform |
| Zone spread | At least two minimum replicas on a zone redundant environment | Not run | Container platform |
| Guardrails | Compliant and non-compliant cases for Checkov, OPA and Azure Policy | Gap; no controls | Policy engineer |

### Reviews needed before relying on this pattern

| Reviewer role | Question to answer | Status |
| --- | --- | --- |
| Evidence verifier | Does each cited page support the statement made? | Not done |
| Design reviewer, independent of the author | Do the choices and trade-offs hold? | Not done |
| Security and network owners | Are exposure, egress, roles and encryption acceptable? | Not done |
| Operations owner | Can monitoring, rebuild and recovery be run? | Not done |
| Consumer team | Can the application meet the runtime constraints? | Not done |

## Operations

- Watch environment health, so a blocked environment is fixed well inside 90 days.
- Check at an agreed interval that standby and rarely used environments still
  exist and are healthy.
- Alert on failed revisions, replica shortfall, request errors, latency,
  restarts, job failures and quota use; thresholds are not designed.
- Record the approved image digest and retain the previous one for rollback. [Container Apps checks the registry at each container start and its managed identity pull requires ACR to accept ARM audience tokens](https://learn.microsoft.com/azure/container-apps/managed-identity-image-pull). Test a fresh start against both digests with the actual pull identity.
  Revision mode and traffic shifting are not designed (gap).
- Before choosing a log destination, check whether the Azure Monitor option
  needs a diagnostic setting, and whether the Log Analytics option uses a
  workspace shared key that could reach Terraform state. Both are unverified.
  Name the log categories to keep.
- Review role assignments that can read secrets, change apps or start jobs.
- Rebuild environments from code and exercise the rebuild.
- Review exceptions, retirements and quotas at each review date.

No runbook exists (gap).

## Known limitations

- No component, entrypoint, controls or tests.
- Private name resolution, subnet sizing and platform outbound dependencies are
  unverified and block a build.
- Prices, SLA percentages and regional availability are unverified.
- Ingress authentication, edge protection, revision rollout, management-plane
  roles and multiple-region design are not designed.

## Related artefacts and sources

- [Private Link pattern](../networking/privatelink-standard.md): endpoint and
  DNS behaviour for the private endpoint variant and for private dependencies.
- [Container Apps platform reference architecture](../../reference-architectures/containers/azure-container-apps-platform.md)
- [Compute selection guide](../../tech-select-guide/technology-selection-guide-compute.md)
- [Container Apps resource standard](../../standards/container-apps.md): what every
  production instance must have.
- [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and
  [ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md) (both
  Recommended). ADR-0002 asks for digest references where the platform supports
  them; confirm that for Container Apps.
- [Facts file](../../../sources/claims/containerapps-standard.yaml): quoted
  evidence for the Microsoft Learn links above. The author did not open the
  pages, and nothing was verified in a deployment.
