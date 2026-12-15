---
type: reference-architecture
maturity: guidance
sources_checked: null
review_by: 2027-06-08
---

# Azure App Service platform

This is a design for a shared hosting service. A platform team runs it, and
workload teams put web apps and APIs on it. It uses Azure App Service, which
runs your code or container without you managing virtual machines.

It is guidance only. The narrow implementation below supplies selected configuration. No Azure acceptance or architecture approval is recorded.

- To check fit, read [Business need and applicability](#business-need-and-applicability).
- Before you build, read [Data loss and hard-to-change choices](#data-loss-and-hard-to-change-choices).
- To see what you must decide, read [Platform architecture and decisions](#platform-architecture-and-decisions).
- To build a first non-production app, follow [First non-production app](#first-non-production-app).

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance, not deployable |
| Version | 0.1 |
| Domain | Compute, with containers, network, security and operations dependencies |
| Owner | Compute platform owner recommended, unassigned |
| Last reviewed | 2026-12-08, document and source pages only. No person has reviewed it |

## Business need and applicability

Use this design when a web application's runtime, network and operating needs
fit App Service. The
[compute guide](../../tech-select-guide/technology-selection-guide-compute.md)
routes suitable web applications there, including Web App for Containers (App
Service running your own container image).

Choose something else when:

- you need control of the operating system: assess
  [virtual machines](azure-virtual-machine-platform.md)
- you need Kubernetes: assess
  [Azure Kubernetes Service (AKS)](../containers/azure-kubernetes-service-platform.md).

The design is a reusable hosting service, not an application design. The current
baseline, demand and organisational target are unknown. Before selection, verify
that region, plan, operating system, image, features and quotas are compatible.

An **App Service plan** is the set of compute instances (virtual machines) that
runs your apps. Every app runs in one plan. The plan sets the operating system,
region, pricing tier, instance size and instance count (AS-SRC-005).

### Data loss and hard-to-change choices

- **Linux custom containers lose writes by default.** Persistent storage is
  disabled by default (AS-SRC-004). See [Container variant](#container-variant).
- **Offboarding deletes resources.** Keep required data first. See
  [Offboarding](#offboarding).
- **The unique default hostname is set only when the app is created**
  (AS-SRC-010). It cannot be added later.
- **The outbound subnet size cannot change after assignment** (AS-SRC-008).
- **A plan's region cannot change** (AS-SRC-014).
- **Registry hardening can stop image pulls.** See
  [Container variant](#container-variant).

### Platform service contract

| Element | Recommendation or gap |
| --- | --- |
| Consumers and interfaces | Authorised teams request an app and deploy code or an image through agreed management and deployment interfaces. Client and API versions, tenancy and eligibility are unverified. |
| Variants and prerequisites | Code-based web app and custom-container web app are candidates, not supported commitments. The consumer supplies runtime or image, ownership, traffic, data, dependencies and recovery needs. The platform team checks plan and region compatibility. |
| Excluded | Docker Compose multi-container apps. The feature retires on 31 March 2027, and sidecar containers (helper containers beside the main one) succeed it (AS-SRC-004). Existing Compose apps follow [Microsoft's migration guidance](https://azure.github.io/AppService/2025/04/01/Docker-compose-migration.html). |
| Expectations | Your organisation supplies availability, support hours, deployment time, capacity and cost targets. It also supplies the recovery point objective (RPO, how much data you can lose) and recovery time objective (RTO, how long recovery can take). No service level objective (SLO) is agreed. |
| Responsibility | The platform team recommends plan, common access and monitoring configuration. The consumer owns code or image, application configuration and recovery validation. Operating system, runtime, patching and container maintenance boundaries need confirmation per variant. |

## Requirements and traceability

For provisioning requirements and verification steps, see the [App Service standard](../../standards/app-service.md).

| Source | What it is |
| --- | --- |
| AS-SRC-001 | The [compute guide](../../tech-select-guide/technology-selection-guide-compute.md) and the authoring request |
| AS-SRC-002 | Guardrails [GR-001](../../standards/all-resources/GR-001-network-isolation.md) (network isolation), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) (encryption and TLS) and [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) (cost tags) |
| AS-SRC-003 | [App Service overview](https://learn.microsoft.com/azure/app-service/overview) |
| AS-SRC-004 | [Configure a custom container](https://learn.microsoft.com/azure/app-service/configure-custom-container) |
| AS-SRC-005 | [Hosting plans overview](https://learn.microsoft.com/en-us/azure/app-service/overview-hosting-plans) |
| AS-SRC-006 | [Secure your App Service deployment](https://learn.microsoft.com/en-us/azure/app-service/overview-security) |
| AS-SRC-007 | [Private endpoints](https://learn.microsoft.com/en-us/azure/app-service/overview-private-endpoint) and [access restrictions](https://learn.microsoft.com/en-us/azure/app-service/overview-access-restrictions) |
| AS-SRC-008 | [Virtual network integration](https://learn.microsoft.com/en-us/azure/app-service/overview-vnet-integration) and [its routing](https://learn.microsoft.com/en-us/azure/app-service/configure-vnet-integration-routing) |
| AS-SRC-009 | [Disable basic authentication](https://learn.microsoft.com/en-us/azure/app-service/configure-basic-auth-disable) |
| AS-SRC-010 | [Prevent subdomain takeovers](https://learn.microsoft.com/en-us/azure/app-service/reference-dangling-subdomain-prevention) |
| AS-SRC-011 | [Reliability in App Service](https://learn.microsoft.com/en-us/azure/reliability/reliability-app-service) and [Health check](https://learn.microsoft.com/en-us/azure/app-service/monitor-instances-health-check) |
| AS-SRC-012 | [Deployment slots](https://learn.microsoft.com/en-us/azure/app-service/deploy-staging-slots) |
| AS-SRC-013 | [Runtime support policy](https://learn.microsoft.com/en-us/azure/app-service/language-support-policy), [TLS certificates](https://learn.microsoft.com/en-us/azure/app-service/configure-ssl-certificate) and [diagnostic logs](https://learn.microsoft.com/en-us/azure/app-service/troubleshoot-diagnostic-logs) |
| AS-SRC-014 | [Manage an App Service plan](https://learn.microsoft.com/en-us/azure/app-service/app-service-plan-manage) |
| AS-SRC-015 | [Registry authentication scopes](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-disable-authentication-as-arm) |
| AS-SRC-016 | [Registry ABAC repository permissions](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-rbac-abac-repository-permissions) |

Repository sources and Microsoft Learn pages were read on 2026-12-08. The
[facts file](../../../sources/claims/azure-app-service-platform.yaml) holds
quotes for the Microsoft Learn pages. No person has completed a source check, so
`sources_checked` stays empty. Behaviour of your configuration, regional
availability and guide comparisons remain **unverified**. The authoring request
is not a versioned requirements record.

| ID and source | Requirement and design response | Acceptance and evidence gap |
| --- | --- | --- |
| AS-REQ-001, AS-SRC-001, 003, 004 | Offer code and custom-container hosting with an explicit contract (AS-DEC-001). | Confirm API, runtime, image and plan compatibility. Platform owner. |
| AS-REQ-002, AS-SRC-002 | Control paths, identities, data and transport (AS-DEC-002, GR-001, GR-002). | Flow, TLS, encryption, authorised and denied access tests missing. Security and network owners. |
| AS-REQ-003, AS-SRC-001 | Define availability, deployment and recovery (AS-DEC-003, AS-DEC-005). | Agree SLO, RTO and RPO, then run failure and restore tests. Operations and consumer owners. |
| AS-REQ-004, AS-SRC-001, 002 | Manage capacity, cost and allocation (AS-DEC-004, GR-003). | Plan-level load tests, budget and effective tag reconciliation missing. Platform and FinOps (cloud cost management) owners. |
| AS-REQ-005, AS-SRC-001 | Operate releases and external dependencies (AS-DEC-003, AS-DEC-004). | Candidate operations runbook exists. Onboarding, observability and rollback exercises remain missing. Operations and release owners. |

Requirement and decision IDs are local to this v0.1 design. Repository revision,
enterprise source of truth and machine-readable traceability are unverified.
Owners still need to agree the criteria and decision authority.

## Platform architecture and decisions

Logical view, guidance, version 0.1, reviewed 2026-12-15, owner unassigned.
This logical view separates inbound client and deployment access from outbound application traffic. The private endpoints and integration subnet are distinct. The managed App Service app is outside the customer subnet.
Editable source: [app-service-platform-logical.mmd](../../diagrams/app-service-platform-logical.mmd).
Solid arrows are required in this view. Dashed arrows are optional.

```mermaid
flowchart LR
  accTitle: Azure App Service logical architecture
  accDescr: Clients and release agents use a private endpoint for app and SCM. Responses return there. The app uses virtual network integration.
  client["External: application client"]
  release["External: release agent"]
  subgraph vnet["Customer virtual network"]
    pe["Slot private endpoint (app and SCM)"]
    integration["Delegated integration subnet"]
  end
  app["Azure App Service app and plan"]
  entra["External: Microsoft Entra ID"]
  deps["External: data and secret services"]
  registry["Optional: container registry"]
  monitor["External: Azure Monitor"]
  client -->|"HTTPS request to app"| pe
  release -->|"HTTPS deploy request to SCM"| pe
  pe -->|"Private Link"| app
  app -->|"App or SCM response"| pe
  pe -->|"App response"| client
  pe -->|"SCM response"| release
  app -->|"Outbound integration"| integration
  integration -->|"Read and write"| deps
  integration -.->|"Pull image when configured"| registry
  app -->|"Get token"| entra
  app -->|"Send telemetry"| monitor
```

App and SCM requests use the same slot private endpoint. Responses return through it to their callers. The app uses virtual network integration for outbound dependencies, with identity and monitoring separately controlled. The logical source passed validation and was rendered. Visual inspection remains open. See the deployment view below.

A consumer submits code or a container reference to the management or deployment
interface. The app runs in a plan. Clients reach the app inbound. The app calls
other services outbound, across a separate network boundary. Telemetry and
secrets cross separately owned management boundaries.

| Component | Role and dependency |
| --- | --- |
| App and plan | Hosting and capacity (AS-REQ-001, AS-REQ-004). Plan tier, operating system and runtime version matrix unverified. |
| Registry and release | Container image supply (AS-REQ-005). The [ACR platform](../containers/azure-container-registry-platform.md) (Azure Container Registry) is a design. Test pull permissions and network path. |
| Identity, network and secrets | AS-REQ-002. Enterprise owners supply access, DNS, approved ingress and egress, and secret lifecycle. Feature support per plan unverified. |
| Telemetry and recovery | AS-REQ-003, AS-REQ-005. Operators supply alert routing and protection. The consumer validates app and data restoration. |

| Decision | Recommendation and trade-off | Status |
| --- | --- | --- |
| AS-DEC-001 | Offer code and custom-container variants from a short list of plan tiers. Containers add portability, image maintenance and a registry dependency. | Recommended. Platform owner unconfirmed. |
| AS-DEC-002 | Private by default for inbound and deployment traffic, with controlled outbound. See [Network design](#network-design) and [Security baseline](#security-baseline). | Recommended. Network and security owners. |
| AS-DEC-003 | Release through a staging slot where the tier has slots. Protect external state separately, because a slot swap is not data recovery. Do not assume slots or recovery are available. | Recommended. Operations and consumer owners. |
| AS-DEC-004 | One workload per plan by default. Size it against measured demand. | Recommended. Platform and FinOps owners. |
| AS-DEC-005 | Pick instance, zone, health check, backup and region options from your targets. See [Reliability choices](#reliability-choices). | Recommended. Operations and consumer owners. |

### Deployment view

Separate inbound application and deployment access from outbound integration. The managed application remains outside the customer virtual network.

![App Service private network paths. Separate inbound application and deployment access from outbound integration. The managed application remains outside the customer virtual network.](../../diagrams/app-service-platform-deployment.drawio.svg)

Both inbound rows show the same app and private endpoint for one slot. App and SCM DNS records can resolve to that endpoint. Configure each slot separately and verify its routing and permissions.

[Editable Draw.io source](../../diagrams/app-service-platform-deployment.drawio). Guidance only,
not a deployed topology. Independent visual inspection and configuration
validation remain open.

### Choose code or container

- Choose **code** when a supported runtime meets your needs. App Service offers
  .NET, Java, Node.js, Python and PHP stacks, among others, on Windows or Linux
  (AS-SRC-003). It controls minor and patch versions (AS-SRC-013).
- Choose a **custom container** when you need a specific runtime patch version or
  your own image content (AS-SRC-013). You then maintain the image.

This design does not cover Managed Instance, a Windows-only plan option that
does not support containers (AS-SRC-005).

### Choose a plan tier

Free and Shared run your app on virtual machines shared with other customers,
and cannot scale out (AS-SRC-005). Keep them out of the production list. They
also lack private endpoints and virtual network integration (AS-SRC-007,
AS-SRC-008).

| You need | Tiers that provide it |
| --- | --- |
| Dedicated compute | Basic, Standard, Premium (including v2 to v4) and, with network isolation, Isolated v2 (AS-SRC-005) |
| Inbound private endpoint | Basic, Standard, PremiumV2, PremiumV3, PremiumV4, IsolatedV2 (AS-SRC-007). IsolatedV2 also needs it enabled on the App Service Environment, the dedicated single-tenant deployment. |
| Outbound virtual network integration | Basic, Standard, Premium to Premium v4 (AS-SRC-008). Isolated v2 is already in a virtual network. |
| Deployment slots | Standard, Premium, Isolated. Standard allows five (AS-SRC-012). |
| Zone redundancy | Premium v2 to v4, with at least two instances (AS-SRC-011). |
| Built-in backup | Basic or higher (AS-SRC-011). |

Scale-out limits, quotas and regional tier availability are unverified here.

### Sharing a plan

In dedicated tiers, apps in one plan share its instances and, by default, scale
together (AS-SRC-005). Slots, backups and diagnostic logs use the same CPU and
memory.

The default is one workload per plan. The compute guide says the same for App
Service containers. Share a plan only when a recorded decision shows all apps
have the same trust boundary, criticality and cost owner. Record sharing of
container workloads as a departure from the guide. Sharing can cost less, but
one app can starve another. Assess that noisy-neighbour risk and the cost split.

### Network design

By default, an app's entry point is public (AS-SRC-007). The exception is an app
in an App Service Environment with an internal load balancer. Inbound and
outbound controls are separate. One does not give you the other.

| Path | Recommended default |
| --- | --- |
| Inbound | A private endpoint, and `publicNetworkAccess` set to `Disabled` (GR-001). Access restriction rules do not apply to private endpoint traffic. Use network security groups there (AS-SRC-007). |
| Deployment endpoint | The SCM (source control management) site, also called Kudu, is how code and tools reach the app. Keep it private too. Deployment agents must reach it through the private network. |
| Private DNS | Use the `privatelink.azurewebsites.net` zone. It needs records for both the app and its SCM host name. A private DNS zone group adds both (AS-SRC-007). |
| Outbound | Virtual network integration on a dedicated subnet, separate from the private endpoint subnet (AS-SRC-007, AS-SRC-008). Set `outboundVnetRouting.allTraffic` where outbound traffic must pass your egress controls. |

Without application or all-traffic routing, application traffic to the internet
leaves directly (AS-SRC-008). Configuration traffic, such as image pulls, also uses the
public route by default. The integration subnet must be at least `/28`.
Microsoft recommends twice the addresses of your planned maximum scale. The
`/28` minimum applies to ordinary integration. Multi-plan subnet join requires
at least `/26`, with the joined plans in the same subscription. Size for all
instances and platform upgrades.

For Windows apps, a connection fails if its destination matches a worker
infrastructure address. Check the [worker address ranges by SKU](https://learn.microsoft.com/azure/app-service/overview-vnet-integration)
for both current and intended plan sizes. Check destination subnets, including
private endpoints and VM interfaces, not just the integration subnet. Verify
connectivity after a plan change or scale operation (AS-SRC-008).

Verify private connectivity and public access controls for each path and tier.

Each slot needs its own private endpoint (AS-SRC-007). Private endpoints do not
support FTP.

Public access is an exception under GR-001. Record the reason, compensating
controls, approver and expiry date. Microsoft recommends a web application
firewall in front of the app (AS-SRC-006). If the main site stays public but
deployment is private, set the SCM site's unmatched rule to deny (AS-SRC-007).

### Security baseline

These are recommended starting values. Test each one on every app and slot.

| Setting | Starting value | Test |
| --- | --- | --- |
| Basic publishing credentials (username and password) for FTP and SCM | Off (AS-SRC-009) | A basic sign-in fails. |
| FTP | Disabled, or FTPS only if a recorded need exists (AS-SRC-006) | Plain FTP is refused. |
| HTTPS only | On. It is not on by default (AS-SRC-006). | HTTP redirects to HTTPS. |
| Minimum TLS (Transport Layer Security) version | 1.2 or higher, on the app and SCM site (AS-SRC-006, GR-002) | A TLS 1.1 handshake fails. |
| Calls to Azure services | Managed identity (an Azure-managed credential) with least privilege (AS-SRC-006, GR-002) | No stored credential in app settings. |
| Secrets | Azure Key Vault, read through Key Vault references (AS-SRC-006) | Settings hold references, not values. |
| Logs | Diagnostic settings to central monitoring, including audit logs (AS-SRC-009, AS-SRC-013) | A sign-in attempt appears in the logs. |

Turn off basic publishing credentials with these commands (AS-SRC-009):

```azurecli
az resource update --resource-group <group-name> --name ftp --namespace Microsoft.Web --resource-type basicPublishingCredentialsPolicies --parent sites/<app-name> --set properties.allow=false
az resource update --resource-group <group-name> --name scm --namespace Microsoft.Web --resource-type basicPublishingCredentialsPolicies --parent sites/<app-name> --set properties.allow=false
```

Some deployment methods then stop working, including FTP and local Git. Use
Microsoft Entra ID (Azure's identity service) based deployment instead.

### Container variant

**Image pull.** Use a managed identity with pull-only access to the registry
(AS-SRC-004). Do not use the registry admin account or a stored password. Grant
`AcrPull`, then set `acrUseManagedIdentityCreds` to `true`. A registry that uses
attribute-based (ABAC) repository permissions does not honour `AcrPull`. Grant
`Container Registry Repository Reader` there instead (AS-SRC-016). An App Service
pull with that role is unverified here.

**Do not disable ARM-audience token authentication on a registry that App
Service pulls from.** ARM is Azure Resource Manager. If the registry refuses its
tokens, managed identity pulls fail with an `UNAUTHORIZED` error (AS-SRC-004,
AS-SRC-015). Check the registry before you apply Azure Policy or any hardening from
the [ACR platform](../containers/azure-container-registry-platform.md). The status must be `enabled`:

```azurecli
az acr config authentication-as-arm show -r <registry-name>
```

This departs from Microsoft's registry recommendation to accept only
registry-scoped tokens (AS-SRC-015). The setting applies to the whole registry,
so every client keeps the broader option. Record it as an exception with an
approver and expiry date.

**Network-protected registry.** The app needs virtual network integration and
DNS resolution of the registry (AS-SRC-004). Then route the pull through the
virtual network with `outboundVnetRouting.imagePullTraffic`, or with
`outboundVnetRouting.allTraffic` (AS-SRC-008). The custom container page still
shows `vnetImagePullEnabled`. That is the legacy property, kept for backwards
compatibility.

**Where data goes.** Each consumer must state where the container writes state.

- Linux: persistent storage is disabled by default. Writes to `/home` are then
  not kept across restarts or across instances. `/home` persists only when
  `WEBSITES_ENABLE_APP_SERVICE_STORAGE` is `true`.
- Linux: data written outside `/home` or a mounted Azure storage path is not kept
  across restarts.
- Windows: persistent storage is enabled by default for `C:\home`. When the
  setting is `false`, writes to `C:\home` are not kept across restarts or across
  instances.
- The exception on both is the `LogFiles` folder under that directory. It
  persists across restarts if file system application logging is on (AS-SRC-004).

**Port and startup.** App Service assumes port 80. Set `WEBSITES_PORT` for
another port. Only one port can serve HTTP (AS-SRC-004). Test startup and image
update behaviour.

### Reliability choices

Your organisation supplies the targets. Then pick from these options
(AS-SRC-011, unless marked).

| Option | What to know |
| --- | --- |
| Instance count | Run at least two instances for production, so maintenance or one failed instance does not stop the app. |
| Zone redundancy | Premium v2 to v4, at least two instances, and a supporting region and scale unit (Azure's underlying hosting cluster). More capacity is not guaranteed during a zone failure, so size for the loss. |
| Health check | Choose a path that checks critical dependencies. It needs at least two active instances to reroute traffic. Changing the setting restarts the app. |
| Backup | Basic or higher. From 31 March 2028, custom backups no longer back up linked databases. Use each database's own backup. |
| Region failure | App Service is a single-region service. For regional recovery, deploy to a second region, set up traffic failover and replicate data. |

### Releases and slots

A slot is a second live copy of the app with its own host name. You deploy to it,
check it, then swap it into production. To roll back, swap again (AS-SRC-012).

- Slots share the plan's instances (AS-SRC-005).
- Managed identities, virtual network integration and IP restrictions do not
  swap (AS-SRC-012). Configure each slot.
- Auto swap is not supported on Linux or custom containers (AS-SRC-012).
- On Basic, there are no slots. Define and test another rollback method.

### Cost drivers

- Plan tier and instance size.
- Instance count. Dedicated tiers charge for each instance (AS-SRC-005).
- Number of plans. A plan with no apps still costs money (AS-SRC-014).
- Zone redundancy has no separate charge, but forces at least two instances
  (AS-SRC-011).
- Connected services, such as private endpoints and monitoring.
- Purchased App Service domains and certificates (AS-SRC-005).

### External dependencies

Landing-zone placement, identity, network, governance, telemetry and recovery
are external. Their ownership, supported versions and integration evidence are
not agreed. The existing baseline and implemented topology are unknown.

The [App Service profile](../../patterns/compute/appservice-standard.md) supplies a narrow code-hosting implementation. The
[private ACR pattern](../../patterns/containers/private-acr.md) is buildable
(its standalone registry passed an [Azure component test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md), while private pulls from App Service remain unverified). It applies only if you select that registry.

## Security and Well-Architected assessment

No threat model or risk acceptance exists for this recommendation. Residual risk
and acceptance authority are unverified.

| Threat | Who acts and how |
| --- | --- |
| Image or deployment substitution harms application integrity (AS-REQ-002, AS-REQ-005) | Release and security owners should validate provenance, access and rollback. |
| Misconfigured ingress or stolen credentials expose data (AS-REQ-002) | Network and identity owners should test allowed and denied paths, TLS and credential lifecycle. |
| A shared plan runs out of capacity (AS-REQ-003, AS-REQ-004) | Platform owner should test isolation and alerting. |

| Pillar | Response, trade-off and evidence gap |
| --- | --- |
| Reliability | AS-REQ-003: choose redundancy and restore options. Topology and failure tests unverified. |
| Security | AS-REQ-002, AS-REQ-005: least privilege and private paths. Feature support and threat review missing. |
| Cost Optimization | AS-REQ-004: shared plans can improve utilisation but make cost attribution harder. Test actual costs. |
| Operational Excellence | AS-REQ-005: version releases and monitor dependencies. Candidate runbook exists. Rehearsal and patch hand-offs remain missing. |
| Performance Efficiency | AS-REQ-004: measure plan contention and scaling under representative load. Limits and quotas unverified. |

## Operating model, deployment and guardrails

[Profile](../../patterns/compute/appservice-standard.md), [standard](../../standards/app-service.md), [module](../../../infra/terraform/modules/compute/app-service/README.md), [example](../../../infra/terraform/examples/app-service/README.md) and [runbook](../../runbooks/app-service-operations.md) exist.

The delivered profile creates a Linux P1v3 plan with three workers and zone balancing, plus a Python 3.12 code app.
It disables public access and publishing basic authentication, sets TLS and HTTPS, and assigns system identity.
Network owners supply app and SCM private endpoints and DNS. Identity owners supply grants.
Containers, slots, releases, dependency routes and live health remain outside this profile.

[Named mock assertions](../../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl) inspect planned settings.
They do not prove Azure paths, effective permissions, recovery or operational acceptance.

The reference landing zone does not compose this application profile. Agree protected state ownership before use.

### First non-production app

You build this with your own tooling. The owners shown are recommendations.

1. **Platform and consumer:** record region, names, tags, owner, targets, code or
   container, and plan tier. Done when each has a value and a named approver.
2. **Platform:** create a dedicated-tier plan. Done when the plan shows the
   chosen operating system and tier.
3. **Platform:** create the app with a secure unique default hostname. Portal
   creation does this on supported tiers. With the Azure CLI, set
   `--domain-name-scope` (AS-SRC-010). Done when the hostname contains a hash.
4. **Platform:** apply the [Security baseline](#security-baseline), except Logs,
   which step 8 covers. Done when every other test passes.
5. **Network:** apply the [Network design](#network-design). Done when both host
   names resolve to the private endpoint address from a client network. Public
   requests must be refused.
6. **Platform, containers only:** set up the
   [image pull](#container-variant). Done when the app starts with no
   `UNAUTHORIZED` pull error.
7. **Consumer:** deploy from an agent that can reach the private SCM site, using
   Microsoft Entra ID. Done when the app returns the expected response to a
   private client.
8. **Operations:** turn on diagnostic settings, health check and alerts. Adding a
   diagnostic setting restarts the app (AS-SRC-013). Done when the Logs test in
   the [Security baseline](#security-baseline) passes and a test alert reaches the
   on-call route.
9. **All:** record the results and gaps. This does not make the design approved
   or deployable.

### Running the service

The platform team checks prerequisites and access at onboarding. The consumer
supplies runtime or image and traffic needs. The platform team watches plan
health, capacity and incidents. The consumer watches app behaviour and validates
data recovery. Before a change, test compatibility, rollout and rollback. Keep a
separate data recovery plan.

| Duty | Recommended owner | What to do |
| --- | --- | --- |
| Runtime end of support | Consumer, with platform tracking | Upgrade before the date. Apps keep running afterwards, without security patches from App Service (AS-SRC-013). Set Service Health alerts, because contributors do not get the notices directly. |
| Container image patching | Consumer | Rebuild and redeploy when the base image or dependencies need fixes. |
| Certificates and domains | Platform or consumer, your choice | Managed certificates renew while their prerequisites hold, and do not support private DNS. Key Vault certificates sync within 24 hours. Uploaded certificates need a manual binding update (AS-SRC-013). Track domain renewal. |
| Signals and alerts | Platform and consumer | At minimum, alert on health check status, plan CPU and memory, server errors and response time. Collect audit, access restriction, web and application logs. |

Owners, runbooks, retention, migration, escalation and exception expiry are
unverified. Alert thresholds and patch timelines are inputs.

### Offboarding

Deletion can destroy app content and configuration. First get the data owner's
approval, and export what must be kept. Whether backups survive app deletion is
unverified. Then:

1. Move traffic away. Confirm no requests arrive.
2. Remove or repoint custom domain DNS records **before** deleting the app. A
   record left pointing at a deleted app allows subdomain takeover (AS-SRC-010).
3. Remove custom domain bindings.
4. Remove role assignments and other grants held by the app's managed
   identities. Delete user-assigned identities that nothing else uses.
5. Disconnect virtual network integration. Deleting first can leave a link that
   blocks subnet deletion (AS-SRC-008). Remove private endpoints and DNS records.
6. Delete the app and its slots.
7. If no apps remain, delete the plan (AS-SRC-014).
8. Retain or dispose of data and images under agreed authority.
9. Check the next cost report shows no charge for the removed resources.

### Guardrail coverage

| Guardrail and requirement | Checkov, OPA and tests, Azure Policy | Gap and owner |
| --- | --- | --- |
| GR-001, AS-REQ-002 | Profile mocks inspect public access, publishing, identity, TLS, HTTPS, zones and tags. Live enforcement remains unverified. | Flow, DNS, private endpoint and policy assignment tests missing. Policy and network owners. |
| GR-002, AS-REQ-002 | Profile mocks inspect public access, publishing, identity, TLS, HTTPS, zones and tags. Live enforcement remains unverified. | Verify encryption, TLS and identity across paths. Security and policy owners. |
| GR-003, AS-REQ-004 | Profile mocks inspect public access, publishing, identity, TLS, HTTPS, zones and tags. Live enforcement remains unverified. | Verify effective tags and attribution. Governance and policy owners. |

The [control inventory](../../../infra/policy-as-code/README.md) lists partial
controls for other services and none for App Service. A file existing does
not prove scope, test results or live assignment.

## Current guardrail applicability

Use the [coverage register](../../standards/all-resources/coverage.yaml) for scoped automation and remaining gaps.
The earlier GR-001–003 table does not replace the complete baseline.
The [service standard](../../standards/app-service.md), [profile](../../patterns/compute/appservice-standard.md) and [runbook](../../runbooks/app-service-operations.md) supply these evidence routes.
These are applicable design responses, not completed acceptance. Record workload-specific exclusions and reasons before release.

| Guardrail | Service evidence route | Owner check and remaining boundary |
| --- | --- | --- |
| [GR-004](../../standards/all-resources/GR-004-identity-and-authentication.md) | APP-STD-005, APP-STD-006 | Identity owner tests authorised and denied callers. A configured identity does not prove effective access. |
| [GR-005](../../standards/all-resources/GR-005-least-privilege.md) | APP-STD-006 | Resource owners review grants, inheritance and scope. Dependent role assignments remain separately owned. |
| [GR-006](../../standards/all-resources/GR-006-secrets-and-keys.md) | APP-STD-006 | Apply to certificates, keys and fallback credentials where used. Secret owners supply rotation and recovery evidence. No secret store is created here. |
| [GR-007](../../standards/all-resources/GR-007-security-logging-and-monitoring.md) | APP-STD-012 | Operations verifies source events, retention, access and responder receipt. Configuration does not prove delivery. |
| [GR-008](../../standards/all-resources/GR-008-backup-and-recoverability.md) | APP-STD-001, APP-STD-011 | Service and data owners rehearse rebuild and independent state recovery where state exists. Stateless resources still need configuration recovery. |
| [GR-009](../../standards/all-resources/GR-009-secure-configuration-and-vulnerability-management.md) | APP-STD-013, APP-STD-014 | Security and service owners verify supported versions and applicable threat protection. Full protection remains unproved. |
| [GR-010](../../standards/all-resources/GR-010-data-protection-and-approved-locations.md) | APP-STD-001 | Data owners choose approved locations and classification for payloads, logs and recovery copies. No organisation-specific location is selected. |
| [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) | APP-STD-015 | Engineering reviews the exact plan, dependency versions, rollback and change authority. No deployment approval is implied. |
| [GR-012](../../standards/all-resources/GR-012-continuous-assessment-and-drift-detection.md) | APP-STD-003, APP-STD-004, APP-STD-014 | Operations compares effective configuration with the approved revision and tests drift response. Mocks do not prove continuous assessment. |

Check the selected profile and external dependencies. This map establishes no policy assignment, live result or exception.

## Promotion gates and open items

These gates are recommended, not agreed. All acceptances are missing.

- **Design:** the platform architect checks sources, contract and traceability.
- **Architecture:** architecture, security, engineering and operations each
  review the design, threat model and risks.
- **Deployable:** engineering and operations verify component, controls,
  runbooks and tests.

Environment deployment and live verification are separate steps.

| Open item | Owner and action |
| --- | --- |
| AS-OPEN-001 | Platform owner confirms variants, SLOs and contract. |
| AS-OPEN-002 | Evidence owner reviews the Microsoft Learn claims (AS-SRC-003 to AS-SRC-016), and verifies plan and region details. |
| AS-OPEN-003 | Security, network and policy owners assess threats and control coverage. |
| AS-OPEN-004 | Engineering and operations provide implementation, diagrams, recovery and test evidence. |

All are open. Dates and reviewers are unverified. No checks, deployment or
approval are recorded in this design.
