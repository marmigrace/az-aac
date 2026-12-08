---
type: pattern
status: planned
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private Azure Container Registry golden component

## Document information

| Field | Value |
| --- | --- |
| Status | Planned; independent security review reported an unverified policy issue; not verified end-to-end. ACR and networking work is partial and not yet verified end to end |
| Version | 0.5 |
| Domain | [Containers](../../capabilities/azure-domain-register.yaml) |
| Owner | Container platform owner; Terraform and policy engineering owners to confirm |
| Last reviewed | 2026-12-08; reported local tests reviewed, Azure and end-to-end validation outstanding |

## Purpose and selection

Provide a proposed golden component for **one** Premium Azure Container
Registry (ACR), with public network access and the admin account disabled and
the required resource tags. It is not a complete container platform. The
[registry selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md)
helps assess alternatives.

| Requirement and source | Planned decision | Trade-off / verification |
| --- | --- | --- |
| Private access and disabled public access, [GR-001](../../guardrails/GR-001-network-isolation.md) | Premium registry; private endpoint and DNS supplied externally; disable public access separately | Premium supports Private Link; an endpoint does not itself disable public access. Test all client paths. See [ACR private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints). |
| Encryption and identity, [GR-002](../../guardrails/GR-002-encryption-and-tls.md) | Recommend service-managed encryption; use CMK only for a documented regulatory, contractual or risk requirement. This is a repository recommendation, not a Microsoft mandate. Use encrypted transport and least-privilege identities; disable the admin account. | ACR uses service-managed encryption at rest by default; Premium CMK must be enabled at registry creation and is unsupported by this module. Assess requirements before creation. ACR [supports access over HTTPS](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-intro#container-registry-security-and-access), but no ACR-specific minimum TLS statement was found, so the minimum TLS version is unverified: test the approved baseline and client identity. See [ACR encryption and keys](https://learn.microsoft.com/en-us/azure/container-registry/tutorial-customer-managed-keys) and [ACR authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication). |
| Cost metadata, [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md) | Require its four exact tag keys on the registry | Operators supply approved, non-sensitive values and verify cost attribution. |
| Artifact traceability, [ADR-0002](../../adrs/0002-immutable-container-promotion-acr.md) **Proposed** | External release process records and verifies a digest; deploy by digest where supported | Digest alone does not establish provenance or safety; neither promotion nor immutability is implemented by this component. |

## Assumptions, dependencies and constraints

The component's intended scope is the registry only. It must not create or
configure the dependencies below; cross-domain composition is external and
must not use sibling module calls.

| Dependency | Owner / responsibility | Verification |
| --- | --- | --- |
| Private endpoint, network paths and DNS | Network/platform owners provide and operate them | Provide appropriate registry and data endpoint DNS records for intended clients; test resolution and reachability from build, release and runtime networks, including expected denials. Disable public access separately. Microsoft-hosted Azure DevOps agents do not support private endpoints; use a self-hosted agent with network line of sight where needed. [Private endpoints](https://learn.microsoft.com/azure/container-registry/container-registry-private-endpoints). |
| Identity and RBAC | Identity/security and platform owners provision identities and least-privilege assignments | Prefer managed identity where supported; verify separate build/push, promotion and runtime/pull permissions, and negative access tests. ACR permissions depend on [role assignment mode](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-built-in-roles-overview); actual mode and assignments are unverified. No admin credentials. |
| Build, promotion and provenance | Build/release and security owners | Record approved digest and provenance; verify destination digest when copying. Assess the import bypass gap or validate an alternative controlled copy, as described below. |
| Runtime | Workload owner provides a compatible runtime | Verify it can authenticate, resolve and pull the approved digest over the intended path. |
| TLS, encryption and operations | Security and platform owners | Verify service encryption, client and service TLS behaviour against the approved baseline; document any exception. Define monitoring, retention and recovery. |
| Tags and policy | Resource and governance owners | Supply approved tag values; verify actual resource tags, policy scope and coverage. |

Premium is chosen for private endpoint support; check current regional
availability, limits, pricing and the private endpoint/DNS design before
adoption. See [ACR service tiers](https://learn.microsoft.com/azure/container-registry/container-registry-skus)
and [ACR private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints).
The [overview](https://learn.microsoft.com/azure/container-registry/container-registry-intro#container-registry-security-and-access)
labels private endpoints preview, but the feature-specific documentation and
[SKU features](https://learn.microsoft.com/azure/container-registry/container-registry-skus#sku-features-and-limits)
describe support without that qualifier. The evidence-verifier identified this
inconsistency on 2026-12-08; verify the target scenario before adoption rather
than assuming a definitive lifecycle status.
This pattern does not provide additional registries, geo-replication,
customer-managed keys, networking, DNS, role assignments, pipelines or runtime.
This module has no CMK support; assess any CMK requirement before registry
creation and coordinate an alternative design with the repository owner.
For CMK, assign key access, rotation, recovery and availability
responsibilities. Do not assume an existing registry can enable CMK in place.

### Effects of the private baseline

Disabling public network access with the trusted-services bypass set to `None`
also blocks trusted Azure services, including Defender for Cloud, from
reaching the registry. `az acr build` no longer works without a dedicated
agent pool or a firewall option. See
[ACR private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints).
Security and build owners must decide how image scanning and image builds are
met before adoption. This component supplies neither an agent pool nor a
firewall rule, and any firewall opening or bypass change needs the GR-001
assessment and exception process.

### Promotion gap for network-restricted registries

[ACR import](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-import-images)
requires the trusted-services network bypass on a network-restricted source or
target registry. This module fixes `network_rule_bypass_option` to `None`, so
Azure-managed import involving this restricted registry is blocked under the
baseline. Bypass alone is insufficient: Microsoft documents a maximum of 50
manifests per imported image and requires a source ACR's home-region/global
endpoint.
Same-tenant import from a source with public access disabled uses its resource
ID; cross-tenant import from such a source is unsupported. Any change to that
fixed setting requires an authorised security
assessment, engineering change, and any required guardrail exception; bypass
is not equivalent to private-only traffic. Alternatively assess an external
controlled-copy client over approved private paths to both registries. Verify
DNS, reachability, pull/push permissions, intermediate storage, failure
handling and destination digest; the tool and operating burden remain to be
chosen. Document the scope, compensating controls, accountable approver and
review or expiry for any required network exception. Neither option is
provided or validated by this pattern. See the
[platform assessment](../../reference-architectures/containers/azure-container-registry-platform.md#promotion-and-encryption-assessment)
for trade-offs and owners.

## Golden component and parameters

| Field | Contract / evidence |
| --- | --- |
| Implementation status | Module and root exist; overall pattern remains planned pending Azure and end-to-end verification |
| Terraform component | [Module and interface](../../../infra/terraform/modules/containers/container-registry/README.md); [resource configuration](../../../infra/terraform/modules/containers/container-registry/main.tf) |
| Version or revision | Repository working tree; final revision and test evidence TBD |
| Baseline in source | One Premium ACR; public network access, admin and anonymous pull disabled; trusted-services bypass `None`; GR-003 tags supplied as input. Deployed configuration has not been verified. |

### Deployment entrypoint

The [single-service root](../../../infra/terraform/examples/container-registry/README.md)
calls the module. It is not a cross-domain composition and does not provide
network or identity dependencies. Direct Terraform use of the root uses Terraform
1.7+, the locked `azurerm` 4.x provider, an existing resource group,
authorised Azure authentication and a runtime-supplied subscription ID. From
`infra/terraform/examples/container-registry/`, initialise and validate using
`terraform init` and `terraform validate`; review a plan with supplied inputs
before any approved deployment. The root defaults to local state; configure
an approved protected remote backend for shared use.

The [Terragrunt unit](../../../infra/terragrunt/examples/container-registry/terragrunt.hcl)
orchestrates the same root with Terraform 1.10.5, Terragrunt 0.72.9 and an
operator-provided existing Azure Storage backend. Its
[operating guide](../../../infra/terraform/examples/container-registry/README.md#terragrunt-with-existing-azure-storage)
specifies runtime backend inputs, Entra authentication, locking, state
migration and approval. Actual backend initialisation and migration remain
unverified. Protect state and plans and never commit
them. No Azure deployment has been reported and end-to-end behaviour is
unverified. Network, identity and release owners must supply dependencies.

The backend hook checks current working backend metadata, not the backend
embedded in a saved plan. The plan scanner also cannot establish plan
provenance, state/backend identity or target subscription. Use a protected
plan just created by this unit and independently verify its provenance and
target backend; do not apply an untrusted or stale plan. A fail-closed
saved-plan provenance workflow remains a gap; see the
[operating guide](../../../infra/terraform/examples/container-registry/README.md#working-directory-and-lockfile).

| Module input | Type / default | Constraint and reason |
| --- | --- | --- |
| `name` | String; required | Source validates 5–50 alphanumeric characters; operator must ensure global availability. |
| `location`, `resource_group_name` | Strings; required | Source rejects blank values; operator selects an approved location and existing resource group and verifies availability. |
| `tags` | Map of strings; required | Source requires non-blank `cost_centre`, `owner`, `environment`, `data_classification`; additional tags allowed. Approved values and sensitive content are not validated. |
| SKU, public access, admin, anonymous pull, bypass | Fixed in source; not inputs | Premium, disabled, disabled, disabled, `None` respectively. A variant requires engineering and architecture review. |

Module outputs are `id`, `name` and `login_server`; the root exposes
`registry_id` and `login_server`. External networking and identity owners
consume the ID as appropriate. These outputs and configuration have not been
verified against an actual deployment.

## Guardrail lifecycle mapping

The [ACR control notes](../../../infra/policy-as-code/ACR.md) document partial,
ACR-only checks, not complete guardrail implementations. Local test reports
are recorded below; Azure Policy definitions exist but are not assigned,
deployed, schema-validated or
evaluated in Azure. Each definition
offers Audit, Deny or Disabled, defaulting to Audit; the effect at an actual
assignment is unknown.

An independent read-only security review reported that the custom
[GR-002 definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json)
uses `notEquals false` for `adminUserEnabled`. With a Deny effect, this may
deny a request that omits the admin property, even if an Azure default would
otherwise apply. This omission/default behaviour is **unverified**, not an
observed Azure outcome. The reviewer ran no tests. Before assignment, the
policy owner must evaluate omitted, explicitly false and explicitly true
values in non-production Azure across supported API versions, including the
intended effect and request paths; record results and resolve the finding.

| Requirement | Checkov | OPA and unit tests | Azure Policy definition, assignment and effect | Gap and owner |
| --- | --- | --- | --- | --- |
| [GR-001](../../guardrails/GR-001-network-isolation.md): public access off; controlled private paths and DNS | [CKV_AAC_ACR_001](../../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py): public access only | [GR-001](../../../infra/policy-as-code/opa/acr/GR_001.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego): public access only | [Definition](../../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json); no assignment or evaluated effect | Network/policy owners: endpoint, approval, DNS, routing and flows are not checked. |
| [GR-002](../../guardrails/GR-002-encryption-and-tls.md): encryption, approved TLS and identity | [CKV_AAC_ACR_002](../../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py): admin disabled only | [GR-002](../../../infra/policy-as-code/opa/acr/GR_002.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego): admin disabled only | [Definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json); no assignment or evaluated effect | Security/policy owners: TLS, encryption, CMK, managed identities and roles are not checked. |
| [GR-003](../../guardrails/GR-003-mandatory-finops-tags.md): required meaningful tags | [CKV_AAC_ACR_003](../../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py): four keys, non-blank values | [GR-003](../../../infra/policy-as-code/opa/acr/GR_003.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego): four keys, non-blank values | [Definition](../../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json): missing and empty comparisons; no assignment or evaluated effect | Governance/policy owners: Azure whitespace behaviour, approved or sensitive values and other resources are not verified; verify actual tags and cost allocation. |

The module, Checkov and OPA source checks reject whitespace-only required
values; non-blank values with surrounding whitespace can pass. This does
not establish meaningful or approved values, and Checkov also rejects strings
containing `${` as potentially unresolved. The unchanged Azure Policy
definition has no explicit whitespace-only comparison; its actual whitespace
behaviour is unverified in Azure. The policy owner must test it before reliance.
Azure tag-key matching differs in case sensitivity from Terraform checks.
Checkov source scans cannot resolve `var.tags`.

For an ACR plan scan, the control notes require the
[scanner](../../../infra/policy-as-code/acr/scan_plan.py) before either
engine; do not use either engine alone as a plan compliance check. The
operator independently supplies the complete, non-empty set of exact managed
ACR instance addresses, one `--expected` per address. The scanner is not an
inventory discovery tool; unsupported address forms and missing, duplicate
or additional registries fail closed. It invokes `terraform show -json` using
a trusted executable on a protected saved plan, then checks the inventory and
policy-relevant values before running both engines on the same private
snapshot. It accepts only format 1.2 with `complete: true` and
`errored: false`; targeted, deferred, errored, ACR deletion-only and unknown
or inconsistent ACR policy fields are rejected. No-op plans are supported.
It requires all three Checkov checks for every expected ACR with no skipped
or failed checks and no OPA denials. Missing tools or unexpected results fail.
Protect plan content and use trusted executables from an appropriately
initialised working directory. See [ACR control notes](../../../infra/policy-as-code/ACR.md)
for commands and limitations.

The scanner covers only the partial ACR checks above, not full guardrail
enforcement, other resources or Azure Policy assignment. It cannot verify
saved-plan provenance, backend, target subscription or deployment.

Run shift-left checks on proposed configuration and OPA
unit tests before deployment; verify policy assignment and effect at the
intended scope, and monitor compliance and drift after deployment. Checks may
not prove DNS, TLS clients, meaningful values or digest workflows. Owners must
manually verify those controls and record exceptions, compensations, approver,
review and expiry in accordance with each guardrail.

## Tests and validation

Latest local results reported on 2026-12-08; they were not rerun by this author:

| Check | Tag engineer report | Requester independent rerun |
| --- | --- | --- |
| Scanner unit tests | 16 passed | 16 passed on the current working tree using `python3 -m unittest discover -s infra/policy-as-code/acr/tests -v` |
| Checkov tests | 3 passed; whitespace fixture failed as expected | 3/3 Python unit tests passed using `/private/tmp/acr-checkov-venv/bin/python -m unittest discover -s infra/policy-as-code/checkov/tests -v` |
| OPA tests | 11 passed | 11/11 passed using `/private/tmp/acr-tooling/opa test infra/policy-as-code/opa/acr -v` |
| Terraform mock tests | 8 passed | Not reported |

Historical reports from earlier on 2026-12-08: engineering reported scanner
14/14, Checkov Python 2/2, OPA 8/8, Terraform mock module 6/6 and root 1/1
passing. The requester reported independent reruns of scanner 14/14 and
Terragrunt backend-guard 8/8 passing. These are not the latest tag test
results.

The requester reported these independent reruns on the current working tree;
the temporary tool paths are not durable. No commit or tested revision was
provided for them; the engineer's commands and tested revision, and retained
artefacts, remain outstanding. The scanner tests and mocks do not establish
that a real saved plan, backend or Azure resource was checked. No Azure backend
initialisation, deployment, policy assignment or cloud evaluation occurred;
the security review finding and integration validation remain unresolved.

| Requirement | Planned positive and negative validation | Owner |
| --- | --- | --- |
| Registry contract | Review reported mock results; inspect plan and deployed resource for one Premium registry, public access, admin and anonymous pull disabled and bypass `None`; test invalid inputs. | Terraform engineer |
| GR-001 | Resolve registry and data endpoints and reach the registry from approved client networks; verify public and unapproved paths are denied. | Network/platform owners |
| GR-002 | Verify deployed encryption and approved TLS across actual paths, intended identity access and denial of unauthorised access; minimum TLS behaviour remains unverified. | Security/platform owners |
| GR-003 | Verify four effective tags and approved values; test missing, empty and whitespace-only values in Azure Policy and reconcile cost reporting. | Governance and policy owners |
| Lifecycle controls | Test each Checkov check, OPA policy and unit test, and Azure Policy definition, assignment and effect against compliant and non-compliant cases. | Policy engineer |
| Release integration | Assess and approve any import bypass or test an alternative; record source and destination digests, reject mismatch, and demonstrate runtime pull by approved digest. Test authorisation and failure handling. | Build/release, security and workload owners |

## Limitations and operations

Premium and private networking incur cost; validate pull capacity and budget.
Define registry monitoring, audit review, retention, recovery and incident
ownership before use. Protect approved artifacts using appropriate
[image locks](https://learn.microsoft.com/azure/container-registry/container-registry-image-lock)
only after testing lock/unlock authority and cleanup effects. Tag and manifest
attributes are distinct; assess and test each intended protection. Locks are
reversible operational controls, not universal or irreversible immutability.
Lock both the tag and the manifest. `acr purge --include-locked` can unlock
locked artefacts, so review purge tasks and who may run or change them
([image locks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock)).
A digest
identifies content but does not establish trusted provenance. An exception to a
guardrail requires the documented approval and review process.
Microsoft recommends unique deployment tags and locking in its
[tagging guidance](https://learn.microsoft.com/azure/container-registry/container-registry-image-tag-version);
digest promotion is the repository's proposal.

Coordinate through the repository owner with Terraform, policy, security and
operational owners to obtain final test evidence and resolve the review finding
and integration validation. Update evidence, control gaps and readiness only
after review.

## Related artefacts and sources

- Operating and example documents: [runbook](../../runbooks/acr.md),
  [sample workload design](../../workload-designs/acr-sample.md),
  [requirement register](../../requirements/acr.yaml).
- [Platform reference architecture](../../reference-architectures/containers/azure-container-registry-platform.md);
  [workload-oriented draft](../../reference-architectures/containers/private-acr-image-release.md);
  [ACR service guide](../../service-guides/containers/azure-container-registry.md).
- [ADR-0002, Proposed](../../adrs/0002-immutable-container-promotion-acr.md);
  [ADR-0001](../../adrs/0001-hub-spoke-private-link-networking.md).
- Microsoft Learn: [ACR overview](https://learn.microsoft.com/azure/container-registry/container-registry-intro),
  [image import](https://learn.microsoft.com/azure/container-registry/container-registry-import-images),
  [ACR authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication),
  [Private Endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns).
- Evidence-verifier findings supplied on 2026-12-08 verify the specific
  Private Link, private DNS, public-access separation, import bypass,
  at-rest encryption, HTTPS support and lock statements above against the
  cited Microsoft sources. They do not verify deployment, control coverage,
  other linked claims or a minimum TLS version. Recheck current documentation
  and the target environment before implementation.
- An independent evidence-verifier review checked on 2026-12-08 the specific
  import limits and restrictions, self-hosted agent requirement, Premium CMK
  at creation, role-mode-dependent permissions, tagging recommendation and
  conflicting private endpoint lifecycle descriptions against the linked
  sources above. It is not evidence of deployment, access or approval.
- Sources for the HTTPS, private baseline effects and purge statements were
  opened and checked 2026-12-08. Behaviour and limits remain unverified in
  Azure.
