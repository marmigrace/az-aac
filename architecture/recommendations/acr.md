---
type: recommendations
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Container Registry: Microsoft recommendations and our answer

Generated from the YAML file beside this page. Do not edit by hand.

Source: [Microsoft guidance for Container Registry](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-best-practices).
There is no Well-Architected service guide for this service, so these rows
come from the pages above and below, not from a service guide.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/secure-container-registry>.
Also used: <https://learn.microsoft.com/en-us/azure/reliability/reliability-container-registry>.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-tag-version>.
Also used: <https://learn.microsoft.com/en-us/azure/container-registry/container-registry-soft-delete-policy>.
Summaries are in our words; read the source before relying on a row.

46 recommendations: 6 in code, 25 for you to do, 15 not covered.

**In code** means code or a check here does it, at least in part: read the note.
**You do it** means we give guidance or a runbook step only.

## Reliability

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| ACR-MS-001 | Use the Premium tier for production and size the tier for your performance needs. | In code | [main.tf](../../infra/terraform/modules/containers/container-registry/main.tf), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl). The module fixes Premium. Nothing sizes or load-tests it against your demand. Microsoft pages differ. The best practices page suggests Standard for most production applications and Premium for hyper-scale and geo-replication; the reliability page says to use Premium for production. We take the safer reading, which can cost more. |
| ACR-MS-002 | Create the registry in a region that supports availability zones. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). Describes zone behaviour; the region is your input and nothing checks it for zone support. |
| ACR-MS-003 | Geo-replicate the registry when you deploy to several regions or need to survive a regional outage. | Not covered | The module creates no replicas. The service guide only says to assess any replication design. |
| ACR-MS-004 | Have clients retry registry operations with exponential backoff and handle failover. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). Advice covers throttling and scale-out only; no client code is supplied. |
| ACR-MS-005 | Set up Service Health alerts and watch registry availability metrics. | Not covered | No alerts or metrics are configured or named. |
| ACR-MS-006 | Test client failover by temporarily turning off routing to a replica. | Not covered | There are no replicas and no failover test. |
| ACR-MS-007 | Keep copies of critical images in external storage or another registry. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). No copy route is built, and the restore source is undecided. |
| ACR-MS-008 | Turn on soft delete to recover deleted artefacts, noting it is a preview without geo-replication support. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [private-acr.md](../../architecture/patterns/containers/private-acr.md). The module does not set it; the choice is yours. Soft-deleted artefacts are billed for storage at the registry's tier price. Soft delete cannot be enabled together with the retention policy, and is not supported with artifact cache. |

## Security

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| ACR-MS-009 | Keep anonymous pull disabled unless the registry is meant to be public. | In code | [main.tf](../../infra/terraform/modules/containers/container-registry/main.tf), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl). Fixed in the module. No Checkov, OPA or Azure Policy check covers it. |
| ACR-MS-010 | Keep the admin account disabled. | In code | [main.tf](../../infra/terraform/modules/containers/container-registry/main.tf), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl), [GR_002_acr_admin.py](../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py), [GR_002.rego](../../infra/policy-as-code/opa/acr/GR_002.rego), [GR-002-acr-admin.json](../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json). The Azure Policy definition is not assigned and has an unresolved review finding. |
| ACR-MS-011 | Accept only ACR-scoped Microsoft Entra tokens, after testing client compatibility. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). The module does not set this policy. |
| ACR-MS-012 | Connect to the registry through a private endpoint. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [private-acr.md](../../architecture/patterns/containers/private-acr.md). The module creates a Premium registry but no endpoint or private DNS. |
| ACR-MS-013 | Disable public network access once private connectivity is in place. | In code | [main.tf](../../infra/terraform/modules/containers/container-registry/main.tf), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl), [GR_001_acr_public_access.py](../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py), [GR_001.rego](../../infra/policy-as-code/opa/acr/GR_001.rego), [GR-001-acr-public-access.json](../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json). Disabled from creation. The Azure Policy definition is not assigned. |
| ACR-MS-014 | Where public access is needed, allow only known IP ranges. | Not covered | The module disables public access and has no IP rule input; no IP rule guidance is given. |
| ACR-MS-015 | Let only the trusted Azure services you use bypass network rules. | In code | [main.tf](../../infra/terraform/modules/containers/container-registry/main.tf), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl). The module allows no trusted services. No policy check covers this setting. |
| ACR-MS-016 | Keep the network-rule bypass for ACR Tasks off unless a task needs it. | Not covered | The module does not set the Tasks bypass policy, and it is not discussed. |
| ACR-MS-017 | Allow the registry endpoint and each regional data endpoint through client firewall rules. | You do it | [acr.md](../../architecture/runbooks/acr.md), [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). Covers private paths and DNS for both endpoints; no outbound firewall rules are given. |
| ACR-MS-018 | Authenticate people and programs with Microsoft Entra ID, not shared credentials. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [azure-container-registry.md](../../architecture/service-guides/containers/azure-container-registry.md). Disabling the admin account helps, but configures no identities and does not block repository tokens. |
| ACR-MS-019 | Use managed identities for Azure-hosted workloads. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [GR-002-encryption-and-tls.md](../../architecture/guardrails/GR-002-encryption-and-tls.md). The module creates no identities. |
| ACR-MS-020 | Give each identity the narrowest built-in role, keeping push, pull and management access apart. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [acr.md](../../architecture/runbooks/acr.md). No role assignments are created or tested. |
| ACR-MS-021 | Limit identities to named repositories with Entra attribute-based access control. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). The module does not set the role assignment mode. |
| ACR-MS-022 | Create a custom role only when built-in roles are too broad. | Not covered | Custom roles are not discussed. |
| ACR-MS-023 | Give clients that cannot use Entra ID repository-scoped tokens. | Not covered | Repository-scoped tokens and scope maps are not described. |
| ACR-MS-024 | Give automation that cannot use a managed identity a service principal with only the roles it needs. | You do it | [GR-002-encryption-and-tls.md](../../architecture/guardrails/GR-002-encryption-and-tls.md). General fallback rule for credentials; no registry role or service principal is set up. |
| ACR-MS-025 | Use a customer-managed key where you must control the encryption key. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [azure-container-registry.md](../../architecture/service-guides/containers/azure-container-registry.md). The module has no key support, and the key must be set when the registry is created. |
| ACR-MS-026 | Sign and verify images with Notary Project rather than Docker Content Trust. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). No signing or verification is built. Docker Content Trust will be removed from Container Registry on 31 March 2028. |
| ACR-MS-027 | Accept only signatures from a trusted certificate authority before deployment. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). Covers verification at deployment; certificate authority trust policy is not covered. |
| ACR-MS-028 | Disable artefact export on network-restricted registries. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). The module does not set the export policy; check promotion and backup routes first. |
| ACR-MS-029 | Scan registry images for vulnerabilities with Microsoft Defender for Containers. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [acr.md](../../architecture/runbooks/acr.md). The private baseline blocks Defender for Cloud; you must choose and test a scanning route. |
| ACR-MS-030 | Protect the identities and storage used to import, export or transfer images. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [private-acr-image-release.md](../../architecture/reference-architectures/containers/private-acr-image-release.md). Mentioned only as something to test for a copy path that is not built. |
| ACR-MS-031 | Assign built-in Azure Policy definitions to audit or enforce registry settings. | You do it | [ACR.md](../../infra/policy-as-code/ACR.md). Custom definitions cover public access, admin account and tags only; none is assigned. |
| ACR-MS-032 | Map built-in policy controls to your regulatory compliance standards. | Not covered | No compliance mapping is given. |
| ACR-MS-033 | Put a resource lock on the registry to prevent accidental deletion. | You do it | [acr.md](../../architecture/runbooks/acr.md), [README.md](../../infra/terraform/modules/containers/container-registry/README.md). The module creates no lock; add a CanNotDelete lock yourself. Its prevent_destroy setting does not stop deletion outside Terraform. Image locks are a different control. |
| ACR-MS-034 | Tag registries with owner, environment and data classification. | In code | [variables.tf](../../infra/terraform/modules/containers/container-registry/variables.tf), [baseline.tftest.hcl](../../infra/terraform/modules/containers/container-registry/tests/baseline.tftest.hcl), [GR_003_acr_tags.py](../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py), [GR_003.rego](../../infra/policy-as-code/opa/acr/GR_003.rego), [GR-003-acr-tags.json](../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json). Checks presence, not approved values. The Azure Policy definition is not assigned. |

## Cost Optimization

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| ACR-MS-035 | Check registry usage and regularly delete unused and untagged content. | You do it | [acr.md](../../architecture/runbooks/acr.md), [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md). No purge or retention is configured. Do not remove manifests still pulled by digest. |

## Operational Excellence

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| ACR-MS-036 | Group repositories into namespaces when teams share a registry. | Not covered | Repository naming is left to you, with no namespace guidance. |
| ACR-MS-037 | Keep the registry in its own resource group. | Not covered | The module takes any existing resource group. |
| ACR-MS-038 | Use stable tags to maintain base images, not for deployments. | You do it | [0002-immutable-container-promotion-acr.md](../../architecture/adrs/0002-immutable-container-promotion-acr.md). Says not to rely on tags for releases; no stable tag scheme for base images is given. |
| ACR-MS-039 | Give every deployment image a unique tag. | You do it | [azure-container-registry-platform.md](../../architecture/reference-architectures/containers/azure-container-registry-platform.md), [0002-immutable-container-promotion-acr.md](../../architecture/adrs/0002-immutable-container-promotion-acr.md). No tag scheme is set; the repository prefers deploying by digest. |
| ACR-MS-040 | Lock deployed images so they cannot be overwritten or deleted. | You do it | [acr.md](../../architecture/runbooks/acr.md), [0002-immutable-container-promotion-acr.md](../../architecture/adrs/0002-immutable-container-promotion-acr.md). Manual step; locks can be reversed. |
| ACR-MS-041 | Send registry resource logs and metrics to a Log Analytics workspace. | You do it | [azure-container-registry.md](../../architecture/service-guides/containers/azure-container-registry.md), [acr.md](../../architecture/runbooks/acr.md). Says to define diagnostic collection; no diagnostic setting or workspace is configured. |
| ACR-MS-042 | Audit sign-ins with the registry login events table. | Not covered | The table is not named. The runbook only lists failed authentication as a signal to define. |
| ACR-MS-043 | Audit push, pull, untag and delete operations with the repository events table. | Not covered | The table and these audits are not described. |

## Performance Efficiency

| ID | Microsoft recommends | Our answer | Evidence and gaps |
| --- | --- | --- | --- |
| ACR-MS-044 | Create the registry in the same region as the hosts that pull from it. | Not covered | The region is your input; no placement advice is given. |
| ACR-MS-045 | Keep images small, for example with multi-stage builds and lighter base images. | Not covered | Image build practice is not covered. |
| ACR-MS-046 | Balance the number of image layers. | Not covered | Image build practice is not covered. |

## Requirements not taken from this guide

These entries in [the requirement register](../../architecture/requirements/acr.yaml)
meet no recommendation above. Each is our own choice or rests on another page;
do not read it as a recommendation of this guide:

ACR-REQ-001, ACR-REQ-005, ACR-REQ-006, ACR-REQ-007, ACR-REQ-011, ACR-REQ-013, ACR-REQ-015, ACR-REQ-016, ACR-REQ-017, ACR-REQ-018, ACR-REQ-019, ACR-REQ-021, ACR-REQ-022.
