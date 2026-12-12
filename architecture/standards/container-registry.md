---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Container Registry standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

If you provision Container Registry, it must meet every line below. To differ, record an exception your organisation approves. **Set by** says what applies the line for you. **Not checked** means nothing stops you getting it wrong.

| ID | You must | Unless | Set by | Checked by | Test or runbook | Source | WAF |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ACR-STD-001 | Use the Premium service tier, which private endpoints require. | No exception | [container-registry](../../infra/terraform/modules/containers/container-registry) | Not checked | None | [Microsoft](https://learn.microsoft.com/en-us/azure/container-registry/secure-container-registry) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ACR-STD-002 (was ACR-REQ-002) | Connect clients to the registry through a private endpoint. | No exception | You set it | Not checked | [acr.md](../../architecture/runbooks/acr.md) | [Microsoft](https://learn.microsoft.com/en-us/azure/container-registry/secure-container-registry) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ACR-STD-003 (was ACR-REQ-008) | Turn off public network access. | Public access is required and approved, limited to selected IP addresses. A recorded exception also needs a skip of the repository policy check. | [container-registry](../../infra/terraform/modules/containers/container-registry) | GR-001 | [GR_001_acr_public_access.py](../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py), [test_acr.py](../../infra/policy-as-code/checkov/tests/test_acr.py), [GR_001.rego](../../infra/policy-as-code/opa/acr/GR_001.rego), [acr_test.rego](../../infra/policy-as-code/opa/acr/acr_test.rego), [GR-001-acr-public-access.json](../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl), [acr.md](../../architecture/runbooks/acr.md) | [Microsoft](https://learn.microsoft.com/en-us/azure/container-registry/secure-container-registry) | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| ACR-STD-004 (was ACR-REQ-009) | Keep the admin account disabled. | No exception | [container-registry](../../infra/terraform/modules/containers/container-registry) | GR-002 | [GR_002_acr_admin.py](../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py), [test_acr.py](../../infra/policy-as-code/checkov/tests/test_acr.py), [GR_002.rego](../../infra/policy-as-code/opa/acr/GR_002.rego), [acr_test.rego](../../infra/policy-as-code/opa/acr/acr_test.rego), [GR-002-acr-admin.json](../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl), [acr.md](../../architecture/runbooks/acr.md) | [Microsoft](https://learn.microsoft.com/en-us/azure/container-registry/secure-container-registry) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| ACR-STD-005 (was ACR-REQ-020) | Keep anonymous pull access disabled. | The registry is intentionally public, approved as an exception. | [container-registry](../../infra/terraform/modules/containers/container-registry) | Not checked | [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl), [acr.md](../../architecture/runbooks/acr.md) | [Microsoft](https://learn.microsoft.com/en-us/azure/container-registry/secure-container-registry) | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [SE:08](https://learn.microsoft.com/en-us/azure/well-architected/security/harden-resources) |
| ACR-STD-006 | Send the registry resource logs to a Log Analytics workspace. | No exception | You set it | Not checked | [acr.md](../../architecture/runbooks/acr.md), [evidence-2026-12-12-diagnostics.md](../../infra/tests/azure/container-registry/evidence-2026-12-12-diagnostics.md) | [Microsoft](https://learn.microsoft.com/en-us/azure/container-registry/secure-container-registry) | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| ACR-STD-007 | Put a CanNotDelete lock on the registry. | No exception | You set it | Not checked | None | [Microsoft](https://learn.microsoft.com/en-us/azure/container-registry/secure-container-registry) | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| ACR-STD-008 (was ACR-REQ-004) | Tag the registry with non-blank cost_centre, owner, environment and data_classification (repository tag keys). | No exception | [container-registry](../../infra/terraform/modules/containers/container-registry) | GR-003 | [GR_003_acr_tags.py](../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py), [test_acr.py](../../infra/policy-as-code/checkov/tests/test_acr.py), [GR_003.rego](../../infra/policy-as-code/opa/acr/GR_003.rego), [acr_test.rego](../../infra/policy-as-code/opa/acr/acr_test.rego), [GR-003-acr-tags.json](../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl), [acr.md](../../architecture/runbooks/acr.md) | [Microsoft](https://learn.microsoft.com/en-us/azure/cloud-adoption-framework/ready/azure-best-practices/resource-tagging) | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| ACR-STD-009 | Scan each image with the Microsoft Defender for Cloud CLI in the build pipeline before release, and block release on findings above a severity the security owner sets (repository choice). | A non-production environment, where the security owner accepts the risk. | You set it | Not checked | None | [Microsoft](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-cli-overview) | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |

## Also required

These must be met too. They are this repository's own requirements, not Microsoft
recommendations. A linked test or runbook does not show that a test passed or that a
procedure has been exercised.

| ID | Requirement | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- |
| ACR-REQ-001 | The registry platform must publish a consumer contract that states its interface, inputs, outputs, external dependencies and ownership boundaries. | [acr.md](../../architecture/runbooks/acr.md) | No test checks the contract or consumer hand-off. | [OE:04](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/tools-processes) |
| ACR-REQ-003 | Registry data must be encrypted at rest to an approved baseline. | None | No test checks encryption at rest. The GR-002 ACR checks cover the admin account only (see ACR-REQ-009). The runbook's encryption steps are untested. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ACR-REQ-005 | The release process must record the image digest and provenance of each release. | [acr.md](../../architecture/runbooks/acr.md) | No test checks digest or provenance recording. | [SE:02](https://learn.microsoft.com/en-us/azure/well-architected/security/secure-development-lifecycle), [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain) |
| ACR-REQ-006 | The registry service must have agreed recovery objectives. | None | No objectives are agreed, so nothing can be tested. The runbook records that recovery objectives are undefined. A single registry is not a recovery strategy. | [RE:04](https://learn.microsoft.com/en-us/azure/well-architected/reliability/metrics) |
| ACR-REQ-007 | The registry must be sized to meet agreed demand and performance criteria. | [acr.md](../../architecture/runbooks/acr.md) | No load test exists, and no thresholds are agreed. Load-test representative pushes and pulls against expected concurrency and current tier limits. | [PE:01](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-targets), [PE:02](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/capacity-planning), [PE:03](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/select-services) |
| ACR-REQ-010 | Approved release content must have both its tag and its manifest locked. | [acr.md](../../architecture/runbooks/acr.md) | No test checks the tag and manifest independently. A registry resource lock alone does not prevent changes to stored images. | [SE:02](https://learn.microsoft.com/en-us/azure/well-architected/security/secure-development-lifecycle), [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain) |
| ACR-REQ-011 | Registry tag values must come from the approved catalogue. | [acr.md](../../architecture/runbooks/acr.md) | No check validates values against a catalogue; no catalogue exists here. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| ACR-REQ-012 | Registry and data endpoint names must resolve to private endpoint addresses for build, release and runtime clients. | [acr.md](../../architecture/runbooks/acr.md) | No test or policy checks name resolution. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| ACR-REQ-013 | Registry data in transit must be encrypted to an approved baseline. | None | No test checks TLS. The minimum TLS version for ACR is unverified. The runbook has no transport encryption step. ACR supports access over HTTPS, but no minimum TLS setting or service baseline is established. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| ACR-REQ-014 | Build, release and runtime identities must have no more registry access than their tasks need. | [acr.md](../../architecture/runbooks/acr.md) | No test checks role assignments. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| ACR-REQ-015 | The release process must verify that the digest of any copied image matches the approved digest. | [acr.md](../../architecture/runbooks/acr.md) | No test checks copy verification. | [SE:02](https://learn.microsoft.com/en-us/azure/well-architected/security/secure-development-lifecycle), [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain) |
| ACR-REQ-016 | Deployments must reference the approved image digest where the platform supports it. | [acr.md](../../architecture/runbooks/acr.md) | No test checks deployment by digest. | [SE:02](https://learn.microsoft.com/en-us/azure/well-architected/security/secure-development-lifecycle), [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain), [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| ACR-REQ-017 | The registry service must apply an agreed retention period to release content. | None | No retention period is agreed or tested. The runbook records that retention is undefined. | [CO:10](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-data-costs) |
| ACR-REQ-018 | The registry service must have a tested recovery procedure. | None | No recovery design, procedure or test exists. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| ACR-REQ-019 | Registry cost must stay within the agreed budget. | [acr.md](../../architecture/runbooks/acr.md) | No cost check exists, and no budget is agreed. Prices are not established; review tier, storage and connectivity costs, capacity and tag-based allocation with the cost owner. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model), [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| ACR-REQ-021 | Lock, unlock, purge and retention authority for release content must be documented. | [acr.md](../../architecture/runbooks/acr.md) | No test checks documented authority or purge tasks. Test authorised and denied lock and unlock operations. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access), [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| ACR-REQ-022 | Registry tag values must be reconciled with cost reporting. | [acr.md](../../architecture/runbooks/acr.md) | No check reconciles costs. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 3 |
| Security | 17 |
| Cost Optimization | 5 |
| Operational Excellence | 7 |
| Performance Efficiency | 1 |

## Also advised by Microsoft

Source: [Microsoft guidance](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-best-practices).
There is no Well-Architected service guide for this service, so these rows
come from the pages above and below, not from a service guide.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/secure-container-registry>.
Also used: <https://learn.microsoft.com/en-us/azure/reliability/reliability-container-registry>.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-tag-version>.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/container-registry-soft-delete-policy>.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/container-registry-intro>.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints>.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/container-registry-import-images>.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/tutorial-customer-managed-keys>.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/container-registry-authentication>.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/container-registry-rbac-built-in-roles-overview>.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/container-registry-skus>.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock>.
Summaries are in our words; read the source before relying on a row.

46 recommendations: 6 in code, 25 for you to do, 15 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

### Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| ACR-MS-001 | Use the Premium tier for production and size the tier for your performance needs. | In code | [main.tf](../../infra/terraform/modules/containers/container-registry/main.tf), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl). The module fixes Premium. Nothing sizes or load-tests it against your demand. Microsoft pages differ. The best practices page suggests Standard for most production applications and Premium for hyper-scale and geo-replication; the reliability page says to use Premium for production. We take the safer reading, which can cost more. Confirm region, name availability, quotas and tier limits yourself; none was verified in Azure. |
| ACR-MS-002 | Create the registry in a region that supports availability zones. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). Azure enables zone redundancy automatically across registry tiers in supported regions. The module selects Premium for private connectivity. It does not check regional zone support or test a zone failure. |
| ACR-MS-003 | Geo-replicate the registry when you deploy to several regions or need to survive a regional outage. | Not covered | The module creates no replicas. The service guide only says to assess any replication design. |
| ACR-MS-004 | Have clients retry registry operations with exponential backoff and handle failover. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). Advice covers throttling and scale-out only; no client code is supplied. |
| ACR-MS-005 | Set up Service Health alerts and watch registry availability metrics. | Not covered | No alerts or metrics are configured or named. |
| ACR-MS-006 | Test client failover by temporarily turning off routing to a replica. | Not covered | There are no replicas and no failover test. |
| ACR-MS-007 | Keep copies of critical images in external storage or another registry. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). No copy route is built, and the restore source is undecided. |
| ACR-MS-008 | Turn on soft delete to recover deleted artefacts, noting it is a preview without geo-replication support. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [private-acr.md](../../architecture/patterns/containers/private-acr.md). The module does not set it; the choice is yours. Soft-deleted artefacts are billed for storage at the registry's tier price. Soft delete cannot be enabled together with the retention policy, and is not supported with artifact cache. |

### Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| ACR-MS-009 | Keep anonymous pull disabled unless the registry is meant to be public. | In code | [main.tf](../../infra/terraform/modules/containers/container-registry/main.tf), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl). Fixed in the module. No Checkov, OPA or Azure Policy check covers it. |
| ACR-MS-010 | Keep the admin account disabled. | In code | [main.tf](../../infra/terraform/modules/containers/container-registry/main.tf), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl), [GR_002_acr_admin.py](../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py), [GR_002.rego](../../infra/policy-as-code/opa/acr/GR_002.rego), [GR-002-acr-admin.json](../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json). The Azure Policy definition is not assigned and has an unresolved review finding. |
| ACR-MS-011 | Accept only ACR-scoped Microsoft Entra tokens, after testing client compatibility. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). The module does not set this policy. |
| ACR-MS-012 | Connect to the registry through a private endpoint. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [private-acr.md](../../architecture/patterns/containers/private-acr.md). The module creates a Premium registry but no endpoint or private DNS. Microsoft-hosted Azure DevOps agents do not support private endpoints; use a self-hosted agent with network line of sight. Microsoft pages differ on lifecycle. The overview labels private endpoints preview, while the private endpoint and tier pages describe support without that qualifier (noted 2026-12-08); verify your scenario before adoption. |
| ACR-MS-013 | Disable public network access once private connectivity is in place. | In code | [main.tf](../../infra/terraform/modules/containers/container-registry/main.tf), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl), [GR_001_acr_public_access.py](../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py), [GR_001.rego](../../infra/policy-as-code/opa/acr/GR_001.rego), [GR-001-acr-public-access.json](../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json). Disabled from creation. The Azure Policy definition is not assigned. Clients need an authorised private path. Check agentless Defender scanning against a private digest with bypass disabled. The build client needs a supported network path. |
| ACR-MS-014 | Where public access is needed, allow only known IP ranges. | Not covered | The module disables public access and has no IP rule input; no IP rule guidance is given. |
| ACR-MS-015 | Let only the trusted Azure services you use bypass network rules. | In code | [main.tf](../../infra/terraform/modules/containers/container-registry/main.tf), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl). The module allows no trusted services. No policy check covers this setting. |
| ACR-MS-016 | Keep the network-rule bypass for ACR Tasks off unless a task needs it. | Not covered | The module does not set the Tasks bypass policy, and it is not discussed. |
| ACR-MS-017 | Allow the registry endpoint and each regional data endpoint through client firewall rules. | You do it | [acr.md](../../architecture/runbooks/acr.md), [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). Covers private paths and DNS for both endpoints; no outbound firewall rules are given. |
| ACR-MS-018 | Authenticate people and programs with Microsoft Entra ID, not shared credentials. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). Disabling the admin account helps, but configures no identities and does not block repository tokens. |
| ACR-MS-019 | Use managed identities for Azure-hosted workloads. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [GR-002-encryption-and-tls.md](../../architecture/standards/all-resources/GR-002-encryption-and-tls.md). The module creates no identities. |
| ACR-MS-020 | Give each identity the narrowest built-in role, keeping push, pull and management access apart. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [acr.md](../../architecture/runbooks/acr.md). No role assignments are created or tested. |
| ACR-MS-021 | Limit identities to named repositories with Entra attribute-based access control. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). The module does not set the role assignment mode. |
| ACR-MS-022 | Create a custom role only when built-in roles are too broad. | Not covered | Custom roles are not discussed. |
| ACR-MS-023 | Give clients that cannot use Entra ID repository-scoped tokens. | Not covered | Repository-scoped tokens and scope maps are not described. |
| ACR-MS-024 | Give automation that cannot use a managed identity a service principal with only the roles it needs. | You do it | [GR-002-encryption-and-tls.md](../../architecture/standards/all-resources/GR-002-encryption-and-tls.md). General fallback rule for credentials; no registry role or service principal is set up. |
| ACR-MS-025 | Use a customer-managed key where you must control the encryption key. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). The module has no key support, and the key must be set when the registry is created. Customer-managed keys need Premium. Our recommendation, not a Microsoft mandate, is service-managed encryption unless a documented regulatory, contractual or risk requirement needs your own key; then assign key access, rotation, recovery and availability responsibilities, and do not assume an existing registry can switch in place. |
| ACR-MS-026 | Sign and verify images with Notary Project rather than Docker Content Trust. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). No signing or verification is built. Docker Content Trust will be removed from Container Registry on 31 March 2028. |
| ACR-MS-027 | Accept only signatures from a trusted certificate authority before deployment. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). Covers verification at deployment; certificate authority trust policy is not covered. |
| ACR-MS-028 | Disable artefact export on network-restricted registries. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). The module does not set the export policy; check promotion and backup routes first. |
| ACR-MS-029 | Scan registry images for vulnerabilities with Microsoft Defender for Containers. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [acr.md](../../architecture/runbooks/acr.md). ACR-STD-009 requires a build pipeline scan. The adopting team must verify the release gate, agentless assessment with bypass disabled and subsequent rescans separately. |
| ACR-MS-030 | Protect the identities and storage used to import, export or transfer images. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [private-acr-image-release.md](../../architecture/reference-architectures/containers/private-acr-image-release.md). Mentioned only as something to test for a copy path that is not built. Import to or from a network-restricted registry needs the trusted-services bypass on that registry, and the bypass alone is not enough, so the module's bypass of None rules out Azure-managed import. An import takes at most 50 manifests per image and uses the source registry's home-region (global) endpoint. Same-tenant import from a source with public access disabled uses its resource ID; cross-tenant import from such a source is unsupported. A controlled copy is neither implemented nor validated. |
| ACR-MS-031 | Assign built-in Azure Policy definitions to audit or enforce registry settings. | You do it | [ACR.md](../../infra/policy-as-code/ACR.md). Custom definitions cover public access, admin account and tags only; none is assigned. |
| ACR-MS-032 | Map built-in policy controls to your regulatory compliance standards. | Not covered | No compliance mapping is given. |
| ACR-MS-033 | Put a resource lock on the registry to prevent accidental deletion. | You do it | [acr.md](../../architecture/runbooks/acr.md), [README.md](../../infra/terraform/modules/containers/container-registry/README.md). The module creates no lock; add a CanNotDelete lock yourself. Its prevent_destroy setting does not stop deletion outside Terraform. Image locks are a different control. |
| ACR-MS-034 | Tag registries with owner, environment and data classification. | In code | [variables.tf](../../infra/terraform/modules/containers/container-registry/variables.tf), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl), [GR_003_acr_tags.py](../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py), [GR_003.rego](../../infra/policy-as-code/opa/acr/GR_003.rego), [GR-003-acr-tags.json](../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json). Checks presence, not approved values. The Azure Policy definition is not assigned. |

### Cost Optimization

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| ACR-MS-035 | Check registry usage and regularly delete unused and untagged content. | You do it | [acr.md](../../architecture/runbooks/acr.md), [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). No purge or retention is configured. Do not remove manifests still pulled by digest. |

### Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| ACR-MS-036 | Group repositories into namespaces when teams share a registry. | Not covered | Repository naming is left to you, with no namespace guidance. |
| ACR-MS-037 | Keep the registry in its own resource group. | Not covered | The module takes any existing resource group. |
| ACR-MS-038 | Use stable tags to maintain base images, not for deployments. | You do it | [0002-immutable-container-promotion-acr.md](../../architecture/standards/decisions/0002-immutable-container-promotion-acr.md). Says not to rely on tags for releases; no stable tag scheme for base images is given. |
| ACR-MS-039 | Give every deployment image a unique tag. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [0002-immutable-container-promotion-acr.md](../../architecture/standards/decisions/0002-immutable-container-promotion-acr.md). No tag scheme is set; the repository prefers deploying by digest. |
| ACR-MS-040 | Lock deployed images so they cannot be overwritten or deleted. | You do it | [acr.md](../../architecture/runbooks/acr.md), [0002-immutable-container-promotion-acr.md](../../architecture/standards/decisions/0002-immutable-container-promotion-acr.md). Manual step; locks can be reversed. |
| ACR-MS-041 | Send registry resource logs and metrics to a Log Analytics workspace. | You do it | [acr.md](../../architecture/runbooks/acr.md), [evidence-2026-12-12-diagnostics.md](../../infra/tests/azure/container-registry/evidence-2026-12-12-diagnostics.md). ACR-STD-006 remains open. The 12 December 2026 test applied a temporary setting but found no `ContainerRegistryLoginEvents` row in 905 seconds. The network blocked the client before authentication. The example and kit retain no diagnostic setting. Repository events, metrics, alert delivery and retention remain untested. |
| ACR-MS-042 | Audit sign-ins with the registry login events table. | Not covered | Repeat the test with an authorised client on a working private path. Match a sign-in to its `ContainerRegistryLoginEvents` record. The blocked request in ACR-MS-041 cannot establish whether delivery works. |
| ACR-MS-043 | Audit push, pull, untag and delete operations with the repository events table. | Not covered | The table and these audits are not described. |

### Performance Efficiency

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| ACR-MS-044 | Create the registry in the same region as the hosts that pull from it. | Not covered | The region is your input; no placement advice is given. |
| ACR-MS-045 | Keep images small, for example with multi-stage builds and lighter base images. | Not covered | Image build practice is not covered. |
| ACR-MS-046 | Balance the number of image layers. | Not covered | Image build practice is not covered. |

### Requirements not taken from this guide

These requirements meet no recommendation above. Each is our own choice or rests
on another page; do not read it as a recommendation of this guide:

ACR-REQ-001, ACR-REQ-005, ACR-REQ-006, ACR-REQ-007, ACR-REQ-011, ACR-REQ-013, ACR-REQ-015, ACR-REQ-016, ACR-REQ-017, ACR-REQ-018, ACR-REQ-019, ACR-REQ-021, ACR-REQ-022.
