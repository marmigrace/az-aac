---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# API Management standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

If you provision API Management, it must meet every line below. To differ, record an exception your organisation approves. **Set by** says what applies the line for you. **Not checked** means nothing stops you getting it wrong.

| ID | You must | Unless | Set by | Checked by | Source | WAF |
| --- | --- | --- | --- | --- | --- | --- |
| APIM-STD-001 | Do not run production on the Developer or Basic v2 tier (Basic v2: repository choice). Turn on zone redundancy where the tier and region support it; on v2 tiers, set it when you create the instance. | Zone redundancy only: tier or region lacks zones, or measured cross-zone latency is too high and the workload owner accepts the risk. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/reliability/reliability-api-management) | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| APIM-STD-002 | Close the gateway to the internet: internal VNet mode, Premium v2 or workspace gateway private injection (set at creation), or a private endpoint with private DNS and public access off. | An approved GR-001 exception allows internet clients behind a web application firewall; if there is none, or the tier has no private option, it names why and the compensating control. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/api-management/secure-api-management) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| APIM-STD-003 | Authenticate each API's callers with OAuth 2.0 or client certificates, not a subscription key alone. Give no client app an all-access or all-APIs (security baseline) subscription key. | Authentication only: the API is anonymous by design and the security owner records it. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/api-management/secure-api-management) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| APIM-STD-004 | Authenticate every backend call: managed identity where it accepts Microsoft Entra ID, else a client certificate or secret credential. Use an identity for Key Vault, system-assigned if firewalled. | Workspace APIs: Microsoft pages disagree on managed identity support. If it fails there, use another credential, held as a secret named value. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/api-management/policy-reference) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| APIM-STD-005 | Keep secret named values and custom domain certificates in Key Vault, not managed ones, with no secret in policy text (repository choice). A private certificate vault needs a KV-STD-003 exception. | Workspace named values cannot use Key Vault: mark them secret. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/api-management/secure-api-management) | [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| APIM-STD-006 | Disable SSL 3.0, TLS 1.0, TLS 1.1 and weak ciphers, keep backend certificate and name validation on, and expose APIs only over HTTPS or WSS (security baseline). | Workspace gateways cannot change protocols or ciphers; Consumption and v2 tiers cannot change ciphers. Validation and the HTTPS or WSS rule still apply. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/api-management/secure-api-management) | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| APIM-STD-007 | Send gateway resource logs to a monitored destination, and alert on gateway capacity (CPU and memory on v2 and workspace gateways) and request errors. | The Consumption tier has no resource logs; alerts still apply to the metrics it offers. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/api-management/secure-api-management) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability), [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [PE:04](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/monitoring) |
| APIM-STD-008 | Turn on Microsoft Defender for APIs and onboard the instance's REST APIs, a few at a time while watching capacity. | Non-production risk accepted by the security owner; or Consumption, workspace or self-hosted gateway APIs, which are unsupported: record the compensating control. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/api-management/protect-with-defender-for-apis) | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| APIM-STD-009 | Keep configuration in code and test restore or redeploy at a set interval (repository choice). On Developer, Basic, Standard and Premium (classic), also back up more often than every 30 days. | No backup with workspace gateways. A private backup storage account needs the trusted-services bypass: record a BLOB-STD-001 exception. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/api-management/api-management-howto-disaster-recovery-backup-restore) | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery), [OE:05](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/infrastructure-as-code-design) |
| APIM-STD-010 | Put a CanNotDelete lock on each production instance. Child resources inherit it, so the release process must lift and restore it, under approval, to delete APIs or other entities. | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/api-management/secure-api-management) | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| APIM-STD-011 | Tag the instance and its private endpoint with non-blank cost_centre, owner, environment and data_classification (repository tag keys). | No exception | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/api-management/secure-api-management) | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| APIM-STD-012 | Keep the direct management API disabled. Disable the developer portal if unused; otherwise turn off anonymous access, open sign-up and username and password sign-in. | Portal only: the security owner approves a public portal with anonymous access or open sign-up. | You set it | Not checked | [Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-api-management) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |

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
| Performance Efficiency | 2 |

## Also advised by Microsoft

Source: [Microsoft guidance](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-api-management).
Also used: <https://learn.microsoft.com/en-us/azure/api-management/secure-api-management>.
Also used: <https://learn.microsoft.com/en-us/azure/reliability/reliability-api-management>.
Also used: <https://learn.microsoft.com/en-us/security/benchmark/azure/baselines/api-management-security-baseline>.
Also used: <https://learn.microsoft.com/en-us/azure/api-management/policy-reference>.
Also used: <https://learn.microsoft.com/en-us/azure/api-management/soft-delete>.
Summaries are in our words; read the source before relying on a row.

104 recommendations: 0 in code, 50 for you to do, 54 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

### Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| APIM-MS-001 | Choose tier and redundancy features that meet each environment's reliability needs. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Open item APM-O02; no tier is chosen. APIM-STD-001 sets only a floor. |
| APIM-MS-002 | Use the service's metrics, logs and alerts to watch reliability signals. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Signals, retention and alerts are TBD. |
| APIM-MS-003 | Define when to add gateway units, allowing for the effect on address space and backends. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Capacity is a recommendation only (APM-D04); no scaling criteria. |
| APIM-MS-004 | Decide whether critical APIs need a dedicated gateway or instance. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Alternatives are listed; none is selected. |
| APIM-MS-005 | Include the gateway SLA and backend reliability in workload service objectives. | Not covered | No guidance on the gateway SLA; SLOs, RTO and RPO are TBD in the reference architecture. |
| APIM-MS-006 | Plan and test backend faults with limits, retries, circuit breakers and error handling. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Failure behaviour is asked for; no policies exist. |
| APIM-MS-007 | Load test from inside your network instead of relying on published throughput. | Not covered | No load test approach; the reference architecture records load evidence as missing. |
| APIM-MS-008 | Plan disaster recovery using backup, infrastructure as code and APIOps, including subscriptions. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). No runbook or recovery test exists. |
| APIM-MS-009 | Enable zone redundancy with at least two units. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-001 covers zones, not the two-unit minimum. Plan spare capacity for a zone loss. |
| APIM-MS-010 | Autoscale units on demand, with your own automation for secondary regions. | Not covered | No autoscale guidance or code. |
| APIM-MS-011 | Use a multiregion topology to survive a regional failure. | Not covered | Not designed. Multiregion needs the classic Premium tier. |
| APIM-MS-012 | Isolate unrelated APIs in workspaces or separate instances. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Isolation is a candidate choice; workspaces are not designed. |
| APIM-MS-013 | Test policy expressions and pair them with resilient error handling. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Policy testing is recommended; no tests exist. |
| APIM-MS-014 | Collect reliability metrics such as limit violations, error rates and dependency health. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). No metric set or collection is defined. |
| APIM-MS-015 | Use built-in backup and restore in the recovery plan, alongside code and APIOps. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-009 requires backups where supported; no restore runbook. Backups expire after 30 days and omit certificates, identity, network, diagnostic and protocol settings. |
| APIM-MS-100 | Add a delete lock to production instances. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-010; not created by code. |
| APIM-MS-102 | Set Resource Health and Service Health alerts, because zone outages are not notified. | Not covered | APIM-STD-007 covers metric alerts only. |
| APIM-MS-103 | On classic tiers, choose when service updates apply and test them early on a non-production instance. | Not covered | Not addressed. |
| APIM-MS-104 | Recover a deleted instance from soft delete within 48 hours. | Not covered | No recovery runbook. |

### Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| APIM-MS-016 | Review the service security baseline and apply what fits. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). The musts take some of it. Microsoft marks the baseline as based on benchmark v1.0 and possibly outdated. |
| APIM-MS-017 | Limit who can manage the service, pipelines and individual APIs. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Separate operator permissions are recommended; no roles are assigned. |
| APIM-MS-018 | Protect sensitive data through the gateway, including regional rules and caching. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Data classification is unknown and caching is not designed. |
| APIM-MS-019 | Use workspaces to segregate teams on a shared instance. | Not covered | Workspaces are not designed. |
| APIM-MS-020 | Decide inbound and outbound network controls, private access and web application firewall. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Paths are unverified. APIM-STD-002 sets the inbound default. |
| APIM-MS-021 | Choose identity providers and OAuth authorisation for APIs. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Supported methods and roles are unverified. APIM-STD-003 sets the minimum. |
| APIM-MS-022 | Use the strongest TLS versions and ciphers your clients support, preferring TLS 1.3. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-006 disables old protocols and weak ciphers; preferring TLS 1.3 is not covered. |
| APIM-MS-023 | Threat model the service and disable or restrict unused components. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). A formal threat model is missing. |
| APIM-MS-024 | Identify required secrets and certificates and where to keep them. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). No inventory. APIM-STD-005 sets where secrets go. |
| APIM-MS-025 | Separate branded custom domains with clear policy scope and certificate ownership. | Not covered | Custom domains are not designed. |
| APIM-MS-026 | Disable the retired direct management API and use Azure Resource Manager. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-012; no setting or check in code. |
| APIM-MS-027 | Expose the gateway only to the places legitimate clients connect from, with NSG rules. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-002 covers public exposure; NSG rules are not designed. |
| APIM-MS-028 | Disable the developer portal if unused, or close sign-up and anonymous access and restrict networks. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-012; restricting portal access to trusted networks is not covered. |
| APIM-MS-029 | Set the narrowest TLS versions, protocols and ciphers for clients and backends. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-006 covers old protocols and weak ciphers. Cipher changes are not possible on Consumption or v2 tiers. |
| APIM-MS-030 | Keep custom certificates in Key Vault. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-005, which also rules out managed certificates. Custom hostnames are not supported on workspace gateways. |
| APIM-MS-031 | Make backends accept traffic only from the gateway. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Network line of sight is described; backend lockdown is the backend owner's and is not designed. |
| APIM-MS-032 | Isolate teams' access with workspaces or a strict APIOps process. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Least privilege is recommended; no workspace or APIOps design. |
| APIM-MS-033 | Hold secrets in Key Vault and expose them through named values; keep non-secrets out of Key Vault. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-005 covers secrets only. |
| APIM-MS-034 | Use a different user-assigned managed identity for different APIs. | Not covered | Per-API identities are not designed. |
| APIM-MS-035 | Prefer OAuth 2.0 to preshared keys or certificates alone for clients. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-003 also accepts client certificates, which Microsoft ranks below OAuth. |
| APIM-MS-036 | Remove response headers that reveal implementation details. | Not covered | No policy guidance. |
| APIM-MS-037 | Do not use API tracing in production. | Not covered | Not addressed. |
| APIM-MS-038 | Use Defender for APIs. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-008; paid plan, REST APIs only, not configured by code. Onboarding adds gateway load, so do it gradually. |
| APIM-MS-039 | Check tokens, IPs, headers and content in gateway policy to protect backends. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Reviewed admission rules are recommended; no policy fragments exist. |
| APIM-MS-040 | Apply secure development lifecycle practices to policy changes. | Not covered | Review of control scope is recommended, but no lifecycle practice is defined. |
| APIM-MS-041 | Use managed identities for service and API dependencies. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-004. |
| APIM-MS-042 | Reach Key Vault, Event Hubs and backends over private connections. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Required line of sight is described; trusted service bypass no longer works from the gateway. Nothing is deployed. |
| APIM-MS-043 | Put internet traffic through a web application firewall and protect public endpoints from DDoS. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Edge security is outside this design; APIM-STD-002 expects a web application firewall on exceptions. DDoS protection is not designed. |
| APIM-MS-044 | Enable the relevant Azure Policy compliance controls. | Not covered | No APIM definition, assignment, Checkov check or OPA policy exists. |
| APIM-MS-087 | Validate request and response content and parameters, and apply the OWASP API Security Top 10 mitigations. | Not covered | No policy fragments or guidance. |
| APIM-MS-088 | Apply rate limits and quotas to protect backends. | Not covered | Not a must: values depend on each API. No limits or guidance. |
| APIM-MS-089 | Require Conditional Access with multifactor authentication for API Management administrators. | Not covered | Identity controls are not designed. |
| APIM-MS-090 | Regenerate subscription keys on a schedule, rotating primary and secondary separately. | Not covered | No rotation procedure. |
| APIM-MS-091 | Authenticate to backends with client certificates. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-004 accepts a client certificate but does not prefer one. |
| APIM-MS-092 | Enable DDoS Protection for classic instances injected in external mode. | Not covered | Not designed. |
| APIM-MS-093 | Front backends protected by a network security perimeter and authenticate to them with managed identity. | Not covered | Not designed. |
| APIM-MS-094 | Connect clients through a private endpoint, then disable public network access. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). Check the tier and the gateway type first. The inbound private endpoint covers the managed gateway only. Verify private DNS and public access after creating the endpoint. Test outbound backend connectivity separately. Review the management endpoint and developer portal independently. |
| APIM-MS-095 | Keep the platform on stv2. | Not covered | No check of platform version. |
| APIM-MS-096 | Turn off username and password sign-in for the developer portal. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-012. |
| APIM-MS-097 | Set the minimum control plane API version to 2019-12-01 or higher. | Not covered | Not set or checked. |
| APIM-MS-098 | Keep <base /> in policy sections so parent scope rules are inherited. | Not covered | No policy tests. |

### Cost Optimization

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| APIM-MS-045 | Model tier, unit and gateway costs and decide on any charge-back. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Pricing and tier are unverified. |
| APIM-MS-046 | Estimate scale-out cost in pre-production and guard against abusive demand driving it. | Not covered | No cost model or scaling criteria. |
| APIM-MS-047 | Use rate and concurrency limits to control load and cost. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Request admission is to be assessed; no limits set. |
| APIM-MS-048 | Decide whether logic is cheaper in the gateway or the backend. | Not covered | Not addressed. |
| APIM-MS-049 | Prefer built-in or shared workspace gateways where isolation allows, with chargeback and quotas. | Not covered | Workspaces are not designed. |
| APIM-MS-050 | Use the cheapest tier that meets the requirements. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). No tier is chosen. |
| APIM-MS-051 | Use non-production tiers or short-lived instances in lower environments. | Not covered | Not addressed. |
| APIM-MS-052 | Scale in when demand falls. | Not covered | No autoscale rules. |
| APIM-MS-053 | Weigh the savings of a federated workspace model. | Not covered | Workspaces are not designed. |
| APIM-MS-054 | Delete workspaces that are no longer used. | Not covered | Workspaces are not designed. |
| APIM-MS-055 | Use the built-in cache where its limits suit the workload. | Not covered | Caching is not designed. |
| APIM-MS-056 | Block malicious traffic before the gateway where it saves more than it costs. | Not covered | No edge protection or cost comparison. |
| APIM-MS-057 | Optimise policy expressions to avoid wasting gateway capacity. | Not covered | No policies exist. |
| APIM-MS-058 | Place processing in the cheapest layer among edge, gateway and backend. | Not covered | Not addressed. |

### Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| APIM-MS-059 | Confirm the team has the skills to operate APIs, networking, monitoring and pipelines. | Not covered | Skills are not assessed. |
| APIM-MS-060 | Document service and API configuration, lifecycle and access processes. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Lifecycle responsibilities are outlined; runbooks are absent. |
| APIM-MS-061 | Standardise on infrastructure as code, APIOps and API linting. | Not covered | No module, pipeline or linter. |
| APIM-MS-062 | Choose the production metrics, logs and queries to run the service. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Signals are TBD. |
| APIM-MS-063 | Load test production workloads regularly. | Not covered | No load testing. |
| APIM-MS-064 | Automate operational tasks outside deployment pipelines. | Not covered | Not addressed. |
| APIM-MS-065 | Standardise hostname and wildcard certificate operations with clear ownership. | Not covered | Hostnames are not designed. |
| APIM-MS-066 | Configure diagnostic resource logs. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-007; no diagnostic setting is created by code. |
| APIM-MS-067 | Use Event Grid to automate on service events. | Not covered | Not addressed. |
| APIM-MS-068 | Avoid a self-hosted gateway where the managed gateway works. | Not covered | Self-hosted gateways are not addressed. |
| APIM-MS-069 | Assign built-in Azure Policy definitions, using deny where available. | Not covered | No assignment or definition for APIM. |
| APIM-MS-070 | Learn the portal diagnostics and network status tools for troubleshooting. | Not covered | No runbook exists. |
| APIM-MS-071 | Send API events that need near real-time reaction to Event Hubs. | Not covered | Not designed. |
| APIM-MS-072 | Allow API tracing in development. | Not covered | Not addressed. |
| APIM-MS-073 | Define backends and backend pools as resources and reference them by ID. | Not covered | Backend configuration is not designed. |
| APIM-MS-074 | Align API versioning with the service's versions and revisions. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Versioned contracts are recommended; versions and revisions are not designed. |
| APIM-MS-075 | Define a consistent change process for APIs, preferably as layered infrastructure as code. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Versioned, reviewed configuration is recommended (APM-D03); no code exists. |
| APIM-MS-099 | Trace requests with Application Insights. | Not covered | Application Insights is not designed. |
| APIM-MS-101 | Tag instances for ownership, environment and data sensitivity. | You do it | [api-management.yaml](../../architecture/standards/api-management.yaml). APIM-STD-011; no check for API Management. |

### Performance Efficiency

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| APIM-MS-076 | Define gateway performance targets and scaling thresholds, per region if multiregion. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Latency and throughput targets are TBD. |
| APIM-MS-077 | Choose tools to collect performance data at the needed detail. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Collection is not designed. |
| APIM-MS-078 | Know how to spot and troubleshoot live performance problems. | Not covered | No runbook exists. |
| APIM-MS-079 | Load test under production conditions. | Not covered | No load testing. |
| APIM-MS-080 | Consider caching or edge services that improve performance. | Not covered | Not designed. |
| APIM-MS-081 | Check service limits against workload needs. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). Limits are unverified (APM-O02). |
| APIM-MS-082 | Scale units automatically to a target capacity. | Not covered | No autoscale rules. |
| APIM-MS-083 | Limit expensive work such as large payload validation and many WebSockets. | Not covered | Not addressed. |
| APIM-MS-084 | Collect performance metrics and compare them with targets. | You do it | [azure-api-management-platform.md](../../architecture/reference-architectures/integration/azure-api-management-platform.md). No metric set or targets. |
| APIM-MS-085 | Set Application Insights sampling that balances visibility and overhead. | Not covered | Application Insights is not designed. |
| APIM-MS-086 | Move latency-heavy logic to the layer that runs it best. | Not covered | Not addressed. |
