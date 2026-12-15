---
type: pattern
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-08
---

# Run a private HTTP service on Azure Container Apps

Guidance, version 0.2, 13 December 2026. Proposed owner is the container platform
owner. Version 0.1 recorded findings on 8 December 2026. Azure tests are **NOT RUN**.
Catalogue `containers-containerapps-standard`.

**Keep all durable data outside the app.** [Replica storage disappears on shutdown](https://learn.microsoft.com/azure/reliability/reliability-container-apps).
Keep the last working image and its configuration. Replacing the environment disrupts every app in it.

## Use this pattern?

Choose this for one stateless web service that needs private clients and
automatic scaling. The [module](../../../infra/terraform/modules/containers/container-apps/README.md)
creates a zone-redundant workload profiles environment, one Consumption app,
a private endpoint, its Domain Name System (DNS) zone group and log export. The platform team owns
the environment. The workload team supplies the image and authenticates every request.

This selects the private endpoint option in
[ACA-DEC-002](../../reference-architectures/containers/azure-container-apps-platform.md).
The former internal-only design without an endpoint still needs an approved
GR-001 exception. This pattern grants none. See the
[compute guide](../../tech-select-guide/technology-selection-guide-compute.md).

| Do not use it when | Why | Instead |
| --- | --- | --- |
| The team needs Kubernetes controls | The app contract exposes a container and an HTTP listener | Assess [private AKS](private-aks.md) |
| The process is a scheduled job or a worker with no ingress | HTTP scaling and probes assume a listener | Design a job or a worker with its own trigger |
| The image needs application secrets or a privileged runtime identity | The only supplied identity pulls images | Review a separate runtime identity and [Key Vault](../../standards/key-vault.md) references first |
| The workload must survive a regional outage | All replicas use one region | Agree a wider recovery design first |

Include standing replicas, requests, network resources, registry, log ingestion and Defender in cost estimates.
[Private endpoints add a management charge even on Consumption](https://learn.microsoft.com/azure/container-apps/billing).

### What you supply

Use the [Container Apps example](../../../infra/terraform/examples/container-apps/README.md).
Confirm the [input checks](../../../infra/terraform/modules/containers/container-apps/variables.tf) before release.

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `location` | Existing test group and short region name with zone support and quota | Platform |
| `environment_name`, `app_name`, `tags` | Separate production and test environments. Supply non-blank `cost_centre`, `owner`, `environment`, `data_classification` | Platform and governance |
| `infrastructure_subnet_id` | Dedicated subnet delegated to `Microsoft.App/environments` | Network |
| `private_endpoint_subnet_id`, `private_dns_zone_id` | Separate endpoint subnet and linked `privatelink.<region>.azurecontainerapps.io` zone in Azure public cloud | Network |
| `registry_login_server`, `pull_identity_id` | Private Azure Container Registry host and user-assigned managed identity with pull access | Registry and identity |
| `image_repository`, `image_digest`, `revision_suffix` | Approved repository and SHA-256 digest, fresh suffix for each release or rollback | Release |
| `target_port`, `concurrent_requests` | App listener separate from health port 8081. Load test a threshold of 1 to 1,000 concurrent requests per replica | Workload |
| `min_replicas`, `max_replicas` | Defaults 2 and 10. Keep the minimum at least 2 and the maximum between that and 30 | Workload |
| `log_analytics_workspace_id` | Approved destination with retention and access restrictions | Operations |
| Deployer identity | Write app, environment, endpoint and diagnostics. Join both subnets and the DNS zone. Assign the supplied identity. Verify effective grants first | Identity |
| State backend | Protected AzureRM backend with a separate key per environment and app pair. Keep shared services in separate state | Platform |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| [Network type](https://learn.microsoft.com/azure/container-apps/networking), [accessibility](https://learn.microsoft.com/azure/container-apps/ingress-overview), [zones](https://learn.microsoft.com/azure/reliability/reliability-container-apps) | A different choice requires a new environment | Choose an external virtual IP with public access **disabled**. Reject replacement plans. Migrate clients separately |
| [Subnet size](https://learn.microsoft.com/azure/container-apps/custom-virtual-networks) | The subnet cannot grow in place | Start at /27 or larger. Reserve infrastructure addresses, plan one address per ten Consumption replicas and double replica headroom during rollout |
| [Environment inactivity or blocked updates](https://learn.microsoft.com/azure/container-apps/environment) | Azure can delete an idle, failed or update-blocked environment after the condition persists for over 90 days | Check resource health and activity. Rehearse a rebuild without the old environment |
| Deleting the previous digest | A fresh replica may no longer start | Retain both images and their provenance through the rollback window |

## Logical diagram

Follow the private client request into the app. The delegated subnet supports
the environment. The client connects through a separate endpoint subnet.

![A private client resolves the app name and reaches the managed environment through Private Link. The runtime pulls a digest by identity and exports logs.](../../diagrams/containerapps-standard-logical.drawio.svg)

The endpoint belongs to the environment. App ingress controls which app can
receive the request. Neither authenticates a caller.
[Edit the logical view](../../diagrams/containerapps-standard-logical.drawio).

## Assumptions, dependencies and constraints

The module references existing services. Stop if the owners cannot confirm these paths.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| [Virtual network](../../standards/virtual-network.md), [network rules](../../standards/network-security-inspection.md) | Network | Compare outbound rules with the [platform list](https://learn.microsoft.com/en-us/azure/container-apps/firewall-integration). Include DNS, intra-subnet traffic, system images, Front Door dependencies, Entra, Monitor, registry and regional storage. Test an allowed path and a prohibited destination |
| [Private DNS and links](../../standards/private-connectivity.md) | Network | [Private Link](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns) and the [CLI example](https://learn.microsoft.com/en-us/azure/container-apps/how-to-use-private-endpoint) use `managedEnvironments`. The [service DNS table](https://learn.microsoft.com/en-us/azure/container-apps/private-endpoints-with-dns) says `managedEnvironment`. Verify the advertised group and actual record before use |
| [Registry](../../standards/container-registry.md) and [identity](../../standards/managed-identity.md) | Registry | Confirm [Azure Resource Manager audience tokens](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity-image-pull) are allowed. Use `AcrPull` for registry role-based access or a repository-conditioned `Container Registry Repository Reader` in [attribute-based mode](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-rbac-abac-repository-permissions). Treat the attached identity as accessible to app code |
| [Azure Monitor](../../standards/azure-monitor.md) and [Log Analytics](../../standards/log-analytics.md) | Operations | Allow export of [console and system logs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/supported-logs/microsoft-app-managedenvironments-logs) to the workspace. Confirm both arrive |
| App contract | Workload | Validate Entra token signature, issuer, audience, lifetime and named principals in the image. Run [HTTP probes](https://learn.microsoft.com/en-us/azure/container-apps/health-probes) on the separate internal listener. A redirect can pass a probe |

## Build it

These instructions are untested. Use only in a separately authorised test after
the network proof, funding and operating owners are confirmed.

Verify resource provider registrations before initialisation.
Set `BACKEND_FILE` and `INPUT_FILE` to absolute paths outside the checkout.

1. Verify each dependency and the release record. Test the image against missing, expired and unauthorised tokens before deployment. Proceed only when every negative case fails closed.
2. Open `infra/terraform/examples/container-apps/`. Run `terraform init -input=false -backend-config="$BACKEND_FILE"` then `terraform validate`. Confirm the expected subscription, state key and provider version.
3. Save a protected plan with `terraform plan -input=false -var-file="$INPUT_FILE" -out=trial.tfplan`. Inspect `terraform show trial.tfplan`. Reject replacements, unrelated changes, public access, extra ingress ports, mutable images or missing diagnostics. External app ingress permits access across the environment boundary. Public access must remain off.
4. Apply only the reviewed file with `terraform apply -input=false trial.tfplan`. Check endpoint approval, DNS, running revision, digest, tags and both peer settings against the plan.
5. Run the [client and recovery checks](../../runbooks/container-apps.md). Require an authorised HTTPS response and denials for anonymous, unauthorised and public requests. Plain HTTP must never serve application content.

## Requirement inheritance

The [Container Apps standard](../../standards/container-apps.md) sets the requirements.
Inherited records a duty. The [guardrail register](../../standards/all-resources/coverage.yaml) records automated coverage.

| ID | Disposition | Reason |
| --- | --- | --- |
| CONTAINERAPPS-STD-001 | Inherited | The module turns zone redundancy on. The platform owner chooses a region with zones |
| CONTAINERAPPS-STD-002 | Inherited | The module turns public network access off |
| CONTAINERAPPS-STD-003 | Inherited | The module turns [insecure HTTP](https://learn.microsoft.com/en-us/azure/container-apps/secure-deployment) off on the app |
| CONTAINERAPPS-STD-005 | Inherited | The module pulls the approved digest by managed identity. The registry owner grants the role and checks private reachability |
| CONTAINERAPPS-STD-006 | Inherited | No secret inputs. Any production secret needs a Key Vault reference |
| CONTAINERAPPS-STD-008 | Inherited | Environment diagnostics route both [log streams](https://learn.microsoft.com/azure/container-apps/log-options) through Azure Monitor to the supplied workspace |
| CONTAINERAPPS-STD-009 | Inherited | Operations sets and tests the alert on failed requests and unusual traffic |
| CONTAINERAPPS-STD-010 | Inherited | Minimum two replicas. Assess [three for ingress](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-container-apps) against measured availability and cost |
| CONTAINERAPPS-STD-011 | Inherited | The module sets a liveness probe on port 8081. The image needs a matching endpoint |
| CONTAINERAPPS-STD-012 | Inherited | Security turns on [Defender posture assessment](https://learn.microsoft.com/en-us/azure/defender-for-cloud/posture-for-serverless-containers) with Serverless Containers outside this root |
| CONTAINERAPPS-STD-013 | Inherited | The image must require authentication before handling traffic. Terraform cannot check this |
| CONTAINERAPPS-STD-014 | Inherited | Four non-blank tags on the app, environment and endpoint. No jobs here |
| CONTAINERAPPS-STD-015 | Inherited | The module puts the environment on your infrastructure subnet. The network owner supplies the virtual network in the same region |
| CONTAINERAPPS-STD-016 | Inherited | The module creates a workload profiles environment with a Consumption profile |
| CONTAINERAPPS-STD-017 | Inherited | The platform owner keeps production and test in separate environments. The module cannot check this |
| CONTAINERAPPS-STD-018 | Inherited | The release owner reviews each plan and rejects replacement (Build it step 3) |
| CONTAINERAPPS-STD-019 | Inherited | The module creates the private endpoint. The network owner supplies the subnet and zone |
| CONTAINERAPPS-STD-020 | Inherited | The module sets [peer encryption](https://learn.microsoft.com/azure/container-apps/ingress-environment-configuration). Verify it separately from peer authentication |
| CONTAINERAPPS-STD-021 | Not applicable | The module configures HTTP ingress only, with no TCP ingress or extra ports |
| CONTAINERAPPS-STD-022 | Inherited | The module attaches your user-assigned identity for the pull |
| CONTAINERAPPS-STD-023 | Inherited | The registry owner keeps ARM audience token authentication on. This root does not set it |
| CONTAINERAPPS-STD-024 | Inherited | The registry owner records the scoped exception. None exists |
| CONTAINERAPPS-STD-025 | Inherited | The root supplies no runtime identity. A design that reaches another Entra resource needs one reviewed first |
| CONTAINERAPPS-STD-026 | Inherited | Security limits secret listing and job start roles to the secret owner's list |
| CONTAINERAPPS-STD-027 | Inherited | The module uses the Azure Monitor destination with a diagnostic setting |
| CONTAINERAPPS-STD-028 | Inherited | The workload owner keeps sensitive data out of console logs. The module exports them unchanged |
| CONTAINERAPPS-STD-029 | Inherited | Operations sets and tests the replica and restart alert. The module creates none |
| CONTAINERAPPS-STD-030 | Inherited | Operations sets and tests the CPU and memory alerts. The module creates none |
| CONTAINERAPPS-STD-031 | Inherited | Operations sets and tests the Service Health alert. The module creates none |
| CONTAINERAPPS-STD-032 | Not applicable | The app has ingress |
| CONTAINERAPPS-STD-033 | Inherited | The module sets a readiness probe on port 8081 and no failure threshold. Compare provider defaults with the standard's starting settings |
| CONTAINERAPPS-STD-034 | Inherited | The module sets a startup probe with a 5 second interval and 24 failures. These differ from the standard's starting settings |
| CONTAINERAPPS-STD-035 | Inherited | Security turns on Registry access in Defender CSPM |
| CONTAINERAPPS-STD-036 | Inherited | The image admits only named principals. Terraform cannot check this |
| CONTAINERAPPS-STD-037 | Not applicable | The module configures no TCP ingress or extra ports |
| CONTAINERAPPS-STD-038 | Inherited | The network owner supplies a dedicated delegated subnet of /27 or larger. The module does not check size or delegation |
| CONTAINERAPPS-STD-039 | Inherited | Where outbound filtering is needed, the network owner routes traffic to a controlled egress. The module sets no route |
| CONTAINERAPPS-STD-040 | Not applicable | The module creates an external environment with public access off, not an internal one |
| CONTAINERAPPS-STD-041 | Inherited | The platform owner reviews environment health at your interval |
| CONTAINERAPPS-STD-042 | Not followed | No pipeline is supplied, and nothing rebuilds the service in another region |
| CONTAINERAPPS-STD-043 | Not applicable | This pattern is for a stateless service. Keep durable data outside the app |
| CONTAINERAPPS-STD-044 | Inherited | The platform owner rehearses a rebuild at your interval. No rehearsal is recorded |
| CONTAINERAPPS-STD-045 | Inherited | The platform owner sets the budget and alerts. The module creates none |
| CONTAINERAPPS-STD-046 | Inherited | The module and example are Terraform in source control. No pipeline is supplied to apply them |
| CONTAINERAPPS-STD-047 | Inherited | The module sets an HTTP scale rule. The workload owner tunes it with a load test. No result is recorded |
| CONTAINERAPPS-STD-048 | Inherited | The workload owner tests replica loss and a failing health endpoint before release |
| CONTAINERAPPS-STD-049 | Inherited | The module attaches your zone to the endpoint. The network owner creates and links it, and checks resolution |

## Run it

The platform team owns capacity and recovery. Workload owners decide when to
roll back based on requests and business outcomes. See the [runbook](../../runbooks/container-apps.md).

| Alert | Signal | Note |
| --- | --- | --- |
| Access denied or failures rising | [Requests by status](https://learn.microsoft.com/en-us/azure/container-apps/metrics) | Check role changes, caller and revision before increasing capacity |
| Revision unhealthy or slow | Restarts, replica count, response times and probe failures | Compare by revision and verify the previous digest is pullable |

| Well-Architected pillar | Change | How to do it safely |
| --- | --- | --- |
| Reliability | Replace a bad [revision](https://learn.microsoft.com/en-us/azure/container-apps/revisions) | In Single mode redeploy the previous digest and compatible settings with a fresh suffix |
| Security | Change identity or network rules | Retest both expected and denied requests, outbound paths and fresh pulls |
| Cost Optimization | Adjust minimum replicas | Compare standing costs against cold starts and zone availability |
| Operational Excellence | Change log routing | Verify both streams and test action group delivery before closing the change |
| Performance Efficiency | Tune [HTTP scaling](https://learn.microsoft.com/azure/container-apps/scale-app) | Load test concurrency at the replica cap, including the effect of peer encryption |

## Gaps and limits

[GR-001](../../standards/all-resources/GR-001-network-isolation.md), [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) and [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) lack service-specific Checkov checks, Open Policy Agent rules and tests, and Azure Policy definitions here.
Partial [GR-011](../../standards/all-resources/GR-011-change-and-deployment-integrity.md) checks (Checkov, OPA and an Audit Azure Policy definition covering `ACR-REQ-016`) compare regular containers against an owner-supplied approved-image list and reject init containers in plan checks, without verifying signatures, jobs or live pulls.
[AzureRM 4.81.0](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/container_app_environment)
labels mutual TLS as preview. Confirm the organisation accepts it and inspect both peer flags directly.
The 30-replica cap is a module choice. Regional capacity, peer encryption, digest pulls, access, recovery time, spend and alert delivery remain unproven.
No approval, exception or live policy assignment is implied.

The earlier candidate risks remain open.

| Risk | Owner and evidence still needed |
| --- | --- |
| CAS-RISK-001 (ACA-TH-001) | Identity owner tests isolation and limits who can change the app or open a console |
| CAS-RISK-002 (ACA-TH-002) | Network owner tests unintended inbound and outbound paths |
| CAS-RISK-003 (ACA-TH-003) | Release owner verifies build provenance, scan results and pull permissions. A matching digest alone cannot prove trust |
| CAS-RISK-004 (ACA-TH-004) | Security and operations owners check for logged secrets, review access and time a rebuild |

## Sources

[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) and
[ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md) are recommendations.
The [facts file](../../../sources/claims/containerapps-standard.yaml) retains earlier evidence and open questions for other variants.
