---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Container Apps standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

If you provision Container Apps, it must meet every line below. To differ, record an exception your organisation approves. **Set by** says what applies the line for you. **Not checked** means nothing stops you getting it wrong.

| ID | You must | Unless | Set by | Checked by | Source | WAF |
| --- | --- | --- | --- | --- | --- | --- |
| CONTAINERAPPS-STD-001 | Use a zone-redundant workload profiles environment (not express) in your own virtual network. Zones, network type and internal or external are fixed. Keep non-production out of production. | The region has no availability zones: skip zone redundancy only. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/reliability/reliability-container-apps) | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| CONTAINERAPPS-STD-002 | Disable public network access on the environment, and reach it through a private endpoint (repository default, GR-001). | An approved GR-001 exception allows an internal environment without a private endpoint, or public ingress for apps that serve the internet by design. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/container-apps/secure-deployment) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| CONTAINERAPPS-STD-003 | Set allowInsecure to false on HTTP ingress, turn on peer-to-peer encryption, and use TCP ingress or extra ports only with application TLS (repository choice for GR-002). | An approved GR-002 exception covers a TCP path or peer-to-peer encryption, for example for its performance cost. Plain HTTP has no exception. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/container-apps/secure-deployment) | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| CONTAINERAPPS-STD-005 | Pull production images from a private registry with managed identity; it must accept ARM audience tokens. Use managed identity for other Entra-protected resources. | The registry or target does not support managed identity, and an approved GR-002 fallback is recorded. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/container-apps/secure-deployment) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| CONTAINERAPPS-STD-006 | Use Key Vault references for production secrets. Give roles with listSecrets (including Operator roles) or jobs/start/action only to principals on the secret owner's list. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/container-apps/manage-secrets) | [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets), [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| CONTAINERAPPS-STD-008 | Store console and system logs in Log Analytics, or use Azure Monitor with a diagnostic setting for both. Use Azure Monitor if the workspace is reached by Private Link. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/container-apps/secure-deployment) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| CONTAINERAPPS-STD-009 | Alert an action group on failed requests (401, 403, 5xx), unusual traffic, replica drops or restarts, CPU, memory and Azure Service Health (repository set; you set thresholds). | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/container-apps/secure-deployment) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| CONTAINERAPPS-STD-010 | Set at least two minimum replicas on every production app. | The workload owner records that lower availability or scale to zero is acceptable. An app without ingress still needs one minimum replica or a custom scale rule. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/reliability/reliability-container-apps) | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| CONTAINERAPPS-STD-011 | Define startup, readiness and liveness probes in the app template of every long-running app that listens on HTTP or TCP (jobs excluded, repository reading). | The app opens no HTTP or TCP port: record how failure is detected. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-container-apps) | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring) |
| CONTAINERAPPS-STD-012 | Turn on Defender CSPM with the Serverless Containers component and Registry access (repository choice). It checks posture only, not runtime threats. | The cloud is sovereign or national, where the capability is not available. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/defender-for-cloud/posture-for-serverless-containers) | [SE:01](https://learn.microsoft.com/en-us/azure/well-architected/security/establish-baseline) |
| CONTAINERAPPS-STD-013 | Require authentication on every app with ingress and allow only named principals (repository choice). Authenticate TCP and extra ports in the app. | The endpoint is anonymous by design and the security owner records it. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/container-apps/secure-deployment) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| CONTAINERAPPS-STD-014 | Tag the environment, apps and jobs with non-blank cost_centre, owner, environment and data_classification values (repository tag keys, GR-003). | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/container-apps/secure-deployment) | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 4 |
| Security | 8 |
| Cost Optimization | 1 |
| Operational Excellence | 2 |
| Performance Efficiency | 1 |

## Also advised by Microsoft

Source: [Microsoft guidance](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-container-apps).
Also used: <https://learn.microsoft.com/en-us/azure/container-apps/secure-deployment>.
Also used: <https://learn.microsoft.com/en-us/azure/reliability/reliability-container-apps>.
Also used: <https://learn.microsoft.com/en-us/azure/container-apps/networking>.
Also used: <https://learn.microsoft.com/en-us/azure/container-apps/ingress-overview>.
Also used: <https://learn.microsoft.com/en-us/azure/container-apps/managed-identity-image-pull>.
Also used: <https://learn.microsoft.com/en-us/azure/container-apps/health-probes>.
Also used: <https://learn.microsoft.com/en-us/azure/container-apps/log-options>.
Also used: <https://learn.microsoft.com/en-us/azure/container-apps/scale-app>.
Also used: <https://learn.microsoft.com/en-us/azure/container-apps/environment>.
Also used: <https://learn.microsoft.com/en-us/azure/container-apps/authentication>.
Also used: <https://learn.microsoft.com/en-us/azure/container-apps/express-overview>.
Also used: <https://learn.microsoft.com/en-us/security/benchmark/azure/baselines/azure-container-apps-security-baseline>.
Summaries are in our words; read the source before relying on a row.

85 recommendations: 0 in code, 52 for you to do, 33 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

### Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| CONTAINERAPPS-MS-001 | Choose an environment type, workload profile and ingress mode that meet reliability targets. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). The pattern starts on the Consumption profile. Premium ingress is not designed. |
| CONTAINERAPPS-MS-002 | Run at least three replicas for apps with ingress, use availability zones, and use several regions for critical workloads. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Three replicas for ingress apps is advice here; CONTAINERAPPS-STD-010 sets the zone floor of two, as the pattern does. Multiple regions are not designed. |
| CONTAINERAPPS-MS-003 | Scale out on HTTP, TCP or custom metrics so the app meets its objective under load. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Scale rules are the consumer's choice and are not tested here. |
| CONTAINERAPPS-MS-004 | Monitor health indicators with logs, metrics and alerts. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). No alert rules or thresholds exist. |
| CONTAINERAPPS-MS-005 | Restart unhealthy containers using health probes and resiliency policies. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Probe behaviour is not designed. Service discovery resiliency policies are in preview. |
| CONTAINERAPPS-MS-006 | Turn on zone redundancy for the environment. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Guidance only; no Terraform. |
| CONTAINERAPPS-MS-007 | Define resource quotas and limits and adjust them from observed use. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Check default quotas before production. Values are not chosen. |
| CONTAINERAPPS-MS-008 | Keep state outside the container in volume mounts, with zone-redundant storage. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). The pattern sends state to an external store. Volume mounts are not designed. |
| CONTAINERAPPS-MS-009 | Configure liveness, readiness and startup probes with suitable thresholds. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). No probe settings are given here. |
| CONTAINERAPPS-MS-010 | Use built-in log streaming, console, metrics and alerts to monitor and debug. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). No alerts or dashboards exist. |
| CONTAINERAPPS-MS-011 | Set service discovery resiliency policies for retries, timeouts and circuit breakers. | Not covered | Not designed. The reliability page marks the feature as preview. |
| CONTAINERAPPS-MS-012 | Configure autoscaling rules for HTTP, TCP or custom metrics. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Replica limits are listed as parameters; rules are not designed. |
| CONTAINERAPPS-MS-013 | Use premium ingress where high throughput or advanced routing is needed. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Mentioned for long requests only; not designed. |
| CONTAINERAPPS-MS-073 | Retry calls to dependencies with exponential backoff and circuit breakers (reliability guide). | Not covered | Application code is outside this repository. |
| CONTAINERAPPS-MS-074 | Make jobs resumable or idempotent, and set retries or parallelism to survive a zone failure (reliability guide). | Not covered | Job design is not covered. |
| CONTAINERAPPS-MS-075 | Configure Dapr component resiliency where Dapr connects to cloud services (reliability guide). | Not covered | Dapr is not designed. The feature is in preview. |
| CONTAINERAPPS-MS-076 | Set scale rules and resource requests for zone loss, and over-provision where fewer replicas cannot be tolerated (reliability guide). | Not covered | Zone loss capacity is not designed. |
| CONTAINERAPPS-MS-077 | Alert on Service Health, replica count drops and request failure rates (reliability guide). | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Required by CONTAINERAPPS-STD-009. The pattern gives no thresholds and does not name Service Health. |
| CONTAINERAPPS-MS-078 | Test behaviour on losing replicas and failing health endpoints (reliability guide). | Not covered | No zone failure test is defined. |
| CONTAINERAPPS-MS-079 | Set a planned maintenance window; critical updates can still occur outside it (reliability guide). | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). No window is chosen. |
| CONTAINERAPPS-MS-080 | For several regions, geo-replicate the registry and replicate data (reliability and security guides). | Not covered | Multiple regions are not designed. |
| CONTAINERAPPS-MS-081 | Avoid automatic deletion: an environment idle, failed or blocking updates for over 90 days is deleted (environment page). | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Watch environment health and keep it rebuildable from code. |

### Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| CONTAINERAPPS-MS-014 | Review the Container Apps security baseline. | You do it | [container-apps.yaml](../../sources/claims/container-apps.yaml). Compared on 2026-12-08. It uses benchmark v1.0 and points to the secure deployment guide. It lists no Defender offering and does not mention the posture coverage in CONTAINERAPPS-STD-012. |
| CONTAINERAPPS-MS-015 | Use Microsoft Entra ID, least-privilege role-based access and managed identities. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md), [azure-container-apps-platform.md](../../architecture/reference-architectures/containers/azure-container-apps-platform.md). Management-plane roles are not designed. |
| CONTAINERAPPS-MS-016 | Keep environments private, control outbound traffic and use private endpoints with public access off. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Outbound destinations the platform needs are unverified. The pattern's baseline is internal with a GR-001 exception. |
| CONTAINERAPPS-MS-017 | Scan images in the pipeline, harden them and use Defender to scan registry images. | You do it | [container-registry.yaml](../../architecture/standards/container-registry.yaml). The registry standard requires a Defender for Cloud CLI scan of each image in the build pipeline before release. No pipeline exists to prove it. Image hardening is not covered. |
| CONTAINERAPPS-MS-018 | Isolate untrusted or tenant-supplied code with sandboxes or dynamic sessions. | Not covered | Neither is designed here. |
| CONTAINERAPPS-MS-019 | Encrypt data in transit and at rest, keep secrets in Key Vault, enforce HTTPS and use mutual TLS between services. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). The security baseline says data at rest is encrypted with Microsoft-managed keys by default and customer-managed keys are not supported. |
| CONTAINERAPPS-MS-020 | Send logs to a monitored destination and remove sensitive data from them. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Log scrubbing is not designed. |
| CONTAINERAPPS-MS-021 | Use confidential workload profiles deliberately where data in use must be protected. | Not covered | Not assessed. |
| CONTAINERAPPS-MS-022 | Assign a managed identity to reach Entra-protected resources without keys. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Guidance only. |
| CONTAINERAPPS-MS-023 | Deploy into a private virtual network. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Guidance only. Private name resolution is an open gap. |
| CONTAINERAPPS-MS-024 | Use private endpoints and disable public network access on the environment. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Offered as a pattern variant, not the baseline. |
| CONTAINERAPPS-MS-025 | Keep certificates and app secrets in Key Vault. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Certificates are not designed. |
| CONTAINERAPPS-MS-026 | Put Application Gateway with Web Application Firewall in front of published apps. | Not covered | Edge protection is not designed. |
| CONTAINERAPPS-MS-027 | Pull from Container Registry with Microsoft Entra ID, not admin credentials. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md), [main.tf](../../infra/terraform/modules/containers/container-registry/main.tf), [GR_002.rego](../../infra/policy-as-code/opa/acr/GR_002.rego). The registry admin setting alone cannot prove that the app can pull an image. Check the pull identity, repository role and registry permission mode. Verify ARM audience token compatibility before rollout. Test initial start and restart with the approved digest and a forbidden repository separately. No such test result is recorded here. |
| CONTAINERAPPS-MS-028 | Restrict traffic to the environment with network security group rules. | You do it | [azure-container-apps-platform.md](../../architecture/reference-architectures/containers/azure-container-apps-platform.md), [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Start from Microsoft's network security group list, cited in the reference architecture. Firewall destinations are unverified. |
| CONTAINERAPPS-MS-029 | Control outbound traffic with user-defined routes to a firewall or appliance. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Guidance only. |
| CONTAINERAPPS-MS-030 | Send logs to Log Analytics, Event Hubs or another monitoring solution. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Log categories are not named. |
| CONTAINERAPPS-MS-031 | Use sandboxes or dynamic sessions for untrusted code, with narrow roles. | Not covered | Not designed. |
| CONTAINERAPPS-MS-032 | Separate environments between workloads and between production and non-production (security guide). | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Guidance only. |
| CONTAINERAPPS-MS-033 | Turn on authentication for app endpoints and restrict clients with client certificates or IP rules (security guide). | You do it | [azure-container-apps-platform.md](../../architecture/reference-architectures/containers/azure-container-apps-platform.md). Authentication is required by CONTAINERAPPS-STD-013. Identity setup, client certificates and IP rules are not designed. |
| CONTAINERAPPS-MS-034 | Require multifactor authentication and compliant devices for management identities (security guide). | Not covered | Tenant Conditional Access is outside this repository. |
| CONTAINERAPPS-MS-035 | Audit configuration with the built-in Azure Policy definitions (security guide). | Not covered | No Container Apps policy definition or assignment exists here. |
| CONTAINERAPPS-MS-082 | Use the built-in token store for authentication tokens (security guide). | Not covered | Not designed. |
| CONTAINERAPPS-MS-083 | Use private registries, not public repositories, for production images (security guide). | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Required by CONTAINERAPPS-STD-005. No check exists. |
| CONTAINERAPPS-MS-084 | Keep audit trails with diagnostic settings and the activity log (security guide). | Not covered | Activity log export and retention are not designed. |

### Cost Optimization

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| CONTAINERAPPS-MS-036 | Choose the pricing plan that fits the usage pattern, including a savings plan for steady compute. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Prices are unverified. Savings plans are not assessed. |
| CONTAINERAPPS-MS-037 | Right-size CPU, memory, storage tiers, images and GPU type. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). No sizing evidence. |
| CONTAINERAPPS-MS-038 | Scale down when demand is low. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Two minimum replicas on production apps add standing cost. |
| CONTAINERAPPS-MS-039 | Shorten network paths to reduce data transfer cost. | Not covered | Not assessed. |
| CONTAINERAPPS-MS-040 | Track spend with budgets, cost alerts and consistent tags. | You do it | [GR-003-mandatory-finops-tags.md](../../architecture/standards/all-resources/GR-003-mandatory-finops-tags.md). GR-003 tag keys are required; no Container Apps check or budget exists. |
| CONTAINERAPPS-MS-041 | Review CPU and memory metrics and adjust allocations. | Not covered | No review routine is defined. |
| CONTAINERAPPS-MS-042 | Scale to zero apps that do not need to run continuously. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). An app without ingress needs a minimum replica or a custom scale rule, or it cannot restart. |
| CONTAINERAPPS-MS-043 | Choose managed disk tiers for stateful apps by need. | Not covered | Storage mounts are not designed. |
| CONTAINERAPPS-MS-044 | Use serverless GPUs with scale to zero for bursty AI work. | Not covered | GPU workloads are not designed. |
| CONTAINERAPPS-MS-045 | Weigh the extra charges for premium ingress and private endpoints. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). The private endpoint charge is noted; prices are unverified. |

### Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| CONTAINERAPPS-MS-046 | Evaluate Container Apps express against standard for new platforms. | Not covered | Express does not meet this standard without approved exceptions: it has no zone redundancy or workload profiles (STD-001), peer-to-peer encryption (STD-003) or Key Vault references (STD-006). |
| CONTAINERAPPS-MS-047 | Deploy with infrastructure as code held in source control. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). No Container Apps module exists. |
| CONTAINERAPPS-MS-048 | Automate deployments, including redeployment to another region. | Not covered | No pipeline or regional redeployment exists. |
| CONTAINERAPPS-MS-049 | Collect diagnostics and application telemetry, including through the OpenTelemetry agent. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). The OpenTelemetry agent is not designed. |
| CONTAINERAPPS-MS-050 | Test failure and load behaviour with chaos and load testing. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Load and scaling tests are listed and none has run. Chaos testing is not designed. |
| CONTAINERAPPS-MS-051 | Tag container apps and related resources consistently. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). No Container Apps tag check exists. |
| CONTAINERAPPS-MS-052 | Enforce governance with Azure Policy. | Not covered | No definition or assignment exists here. |
| CONTAINERAPPS-MS-053 | Standardise telemetry export, sampling, retention and ownership. | Not covered | Not designed. |
| CONTAINERAPPS-MS-054 | Turn on HTTP logs only where needed, with retention, redaction and cost limits. | Not covered | Not designed. |
| CONTAINERAPPS-MS-055 | Keep environment configuration as code with a pipeline that can rebuild it in another region. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Rebuild from code is advised; no code or pipeline exists. |
| CONTAINERAPPS-MS-056 | Release with revisions for blue-green or canary, using versioned image tags. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Release by digest is advised. Revision mode and traffic shifting are not designed. |
| CONTAINERAPPS-MS-057 | Configure Azure Monitor and Application Insights. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). The auto-instrumentation agent is not supported, so use SDKs. |
| CONTAINERAPPS-MS-058 | Enable the managed OpenTelemetry agent. | Not covered | Not designed. |
| CONTAINERAPPS-MS-059 | For Java apps, use the managed Eureka and Config Server components. | Not covered | Java components are not designed. |
| CONTAINERAPPS-MS-085 | Test disaster recovery procedures regularly and record the results (security guide). | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). The pattern asks for a rebuild exercise; none has run. |

### Performance Efficiency

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| CONTAINERAPPS-MS-060 | Keep a capacity plan covering allocations, scale settings and failover. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Subnet sizing inputs are listed; no capacity plan exists. |
| CONTAINERAPPS-MS-061 | Turn on autoscaling. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Rules are not designed. |
| CONTAINERAPPS-MS-062 | Adjust CPU and memory from performance metrics. | Not covered | No review routine is defined. |
| CONTAINERAPPS-MS-063 | Load test regularly. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Advised; not run. |
| CONTAINERAPPS-MS-064 | Put critical and sensitive workloads in separate environments. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Guidance only. |
| CONTAINERAPPS-MS-065 | Pick GPU workload profiles to suit compute-heavy work. | Not covered | GPU workloads are not designed. |
| CONTAINERAPPS-MS-066 | Use premium ingress for latency-sensitive work. | Not covered | Latency use of premium ingress is not designed. |
| CONTAINERAPPS-MS-067 | Configure autoscaling policies and tune them with load tests. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). Not designed or tested. |
| CONTAINERAPPS-MS-068 | Use dedicated workload profiles where performance must be predictable. | You do it | [containerapps-standard.md](../../architecture/patterns/containers/containerapps-standard.md). The pattern uses Consumption unless measurement shows a need. |
| CONTAINERAPPS-MS-069 | Scale on application-specific metrics. | Not covered | No custom metrics are designed. |
| CONTAINERAPPS-MS-070 | Match serverless or dedicated GPUs and GPU type to demand. | Not covered | GPU workloads are not designed. |
| CONTAINERAPPS-MS-071 | Give the ingress proxy dedicated resources and timeouts for high concurrency. | Not covered | Premium ingress settings are not designed. |
| CONTAINERAPPS-MS-072 | Use NFS Azure Files on Premium storage for input and output heavy Linux apps. | Not covered | Storage mounts are not designed. |
