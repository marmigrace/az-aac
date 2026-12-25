---
type: pattern
maturity: buildable
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private Azure Container Registry golden component

## Document information

| Field | Value |
| --- | --- |
| Maturity | Buildable; independent security review reported an unverified policy issue; not verified end-to-end. ACR and networking work is partial and not yet verified end to end |
| Version | 0.5 |
| Domain | Containers |
| Owner | Container platform owner; Terraform and policy engineering owners to confirm |
| Last reviewed | 2026-12-08 (11–12 December 2026 Azure test evidence linked). Standalone registry component tested in Azure, end-to-end private pull, diagnostics and release validation outstanding |

## Purpose and selection

Provide a golden component for **one** Premium Azure Container
Registry (ACR), with public network access and the admin account disabled and
the required resource tags. It is not a complete container platform. The
[registry selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md)
helps assess alternatives. Platform facts about ACR are in the
[platform reference architecture](../../reference-architectures/containers/azure-container-registry-platform.md#platform-design).

| Requirement and source | Recommended decision | Trade-off / verification |
| --- | --- | --- |
| Private access and disabled public access, [GR-001](../../standards/all-resources/GR-001-network-isolation.md) | Premium registry; private endpoint and DNS supplied externally; disable public access separately | Test all client paths. See [platform networking](../../reference-architectures/containers/azure-container-registry-platform.md#networking). |
| Encryption and TLS, [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md) | Use service-managed encryption and encrypted transport | This module does not support CMK. The minimum TLS version is unverified. See [encryption](../../reference-architectures/containers/azure-container-registry-platform.md#promotion-and-encryption-assessment). |
| Registry access, [ACR-STD-004 and ACR-STD-005](../../standards/container-registry.md) | Disable the admin account and anonymous pull. Use least-privilege identities supplied externally. | Verify [identity and access](../../reference-architectures/containers/azure-container-registry-platform.md#identity-and-access) separately. |
| Cost metadata, [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md) | Require its four exact tag keys on the registry | Operators supply approved, non-sensitive values and verify cost attribution. |
| Artifact traceability, [ADR-0002](../../standards/decisions/0002-immutable-container-promotion-acr.md) **Recommended** | External release process records and verifies a digest; deploy by digest where supported | Digest alone does not establish provenance or safety; neither promotion nor immutability is implemented by this component. |

### When to use

Use it when you need one private Azure registry and can supply the private
endpoint, DNS, client paths, identities and release process yourself.

### When not to use

Do not use it where any of these apply:

- customer-managed keys are required;
- public network access is needed;
- more than one registry or geo-replication is needed from this component;
- the promotion path depends on Azure-managed import with this registry;
- hosted `az acr build` or service-side scanning is assumed to work.

Anti-patterns:

- Enabling public access to work around a connection failure.
- Enabling the admin account or anonymous pull to work around a denied pull.
- Changing the trusted-services bypass or adding a firewall opening without
  the GR-001 assessment and exception process.
- Treating a private endpoint as proof that public access is disabled.
- Treating a tag, digest or lock alone as proof of trusted provenance.
- Using either policy engine alone as a plan compliance check.

### Use cases

Illustrative, none tested:

- A build identity pushes images and runtime identities pull them over private
  paths.
- A single registry serves both stages of a workload, so no copy is needed
  (see the [sample workload design](../../workload-designs/acr-sample.md)).

## Logical diagram

**Private ACR component, logical view.** The registry was tested separately from the private client paths.
Version 0.5, 2026-12-08; owner as above.
[Source](../../diagrams/private-acr-logical.mmd).

```mermaid
flowchart LR
  subgraph inputs["Operator inputs (external)"]
    values["External: name, location, resource group and tags"]
  end

  root["In source: single-service root"]

  subgraph component["Component boundary: container registry module"]
    module["In source: registry resource definition"]
  end

  subgraph subnet["Trust boundary: private endpoint subnet (external)"]
    pe["External: private endpoint"]
  end

  subgraph service["Trust boundary: Azure Container Registry service, outside the subnet"]
    acr["Tested component: one Premium registry<br/>public access, admin and anonymous pull disabled<br/>trusted-services bypass None"]
  end

  clients["External: build, release and runtime clients"]
  identity["External: identities and role assignments"]

  values -->|"supply inputs"| root
  root -->|"call"| module
  module -->|"define"| acr
  module -->|"output registry ID and login server"| root
  clients -->|"push or pull"| pe
  pe -->|"Private Link connection"| acr
  clients -->|"authenticate"| identity

  classDef insource stroke-width:4px
  classDef external stroke-width:1px
  class root,module,acr insource
  class values,pe,clients,identity external
```

Legend: "In source" and a thick border mean the item exists in repository
code. "External" means someone else must provide it. No persistent registry or
private client path is deployed. The 11 December Azure test created and removed
one standalone registry.

Text description: an operator supplies inputs to the single-service root,
which calls the module. The module defines one registry and returns its ID and
login server. External clients authenticate with external identities and reach
the registry service through an external private endpoint. The endpoint sits
in a subnet; the registry service does not.

## Assumptions, dependencies and constraints

The component's intended scope is the registry only. It must not create or
configure the dependencies below; cross-domain composition is external and
must not use sibling module calls.

| Dependency | Owner / responsibility | Verification |
| --- | --- | --- |
| Private endpoint, network paths and DNS | Network/platform owners provide and operate them | Provide appropriate registry and data endpoint DNS records for intended clients; test resolution and reachability from build, release and runtime networks, including expected denials. Disable public access separately. See [platform networking](../../reference-architectures/containers/azure-container-registry-platform.md#networking). |
| Identity and RBAC | Identity/security and platform owners provision identities and least-privilege assignments | Verify separate build/push, promotion and runtime/pull permissions, and negative access tests. No admin credentials. See [identity and access](../../reference-architectures/containers/azure-container-registry-platform.md#identity-and-access). |
| Build, promotion and provenance | Build/release and security owners | Record approved digest and provenance; verify destination digest when copying. Resolve the [promotion gap](#promotion-gap-for-network-restricted-registries). |
| Runtime | Workload owner provides a compatible runtime | Verify it can authenticate, resolve and pull the approved digest over the intended path. |
| TLS, encryption and operations | Security and platform owners | Verify service encryption, client and service TLS behaviour against the approved baseline; document any exception. Define monitoring, retention and recovery. |
| Tags and policy | Resource and governance owners | Supply approved tag values; verify actual resource tags, policy scope and coverage. |

This pattern does not provide additional registries, geo-replication,
customer-managed keys, networking, DNS, role assignments, pipelines or runtime.

## Golden component and parameters

| Field | Contract / evidence |
| --- | --- |
| Implementation status | The kit tested one registry. Private pulls and end-to-end release verification remain open. |
| Terraform component | [Module and interface](../../../infra/terraform/modules/containers/container-registry/README.md); [resource configuration](../../../infra/terraform/modules/containers/container-registry/main.tf) |
| Version or revision | Standalone registry tested at commit `013890e` (11 December 2026); end-to-end revision and evidence TBD |
| Baseline in source | One Premium ACR; public network access, admin and anonymous pull disabled; trusted-services bypass `None`; GR-003 tags supplied as input. Check the tested revision and scope below. |

### Deployment entrypoint

**Deleting the registry deletes its images.** Changing `name`, `location` or
`resource_group_name` replaces it. The module sets `prevent_destroy`, so
Terraform rejects a plan that destroys or replaces the registry. Read
[Protect the registry from deletion](../../runbooks/acr.md#protect-the-registry-from-deletion)
before you create one, including a test registry.

The [single-service root](../../../infra/terraform/examples/container-registry/README.md)
calls the module; the module is not a deployment root. The root is not a
cross-domain composition and does not provide network or identity
dependencies. Direct Terraform use of the root uses Terraform
1.7+, the locked `azurerm` 4.x provider, an existing resource group,
authorised Azure authentication and a runtime-supplied subscription ID. From
`infra/terraform/examples/container-registry/`, initialise and validate using
`terraform init` and `terraform validate`; review a plan with supplied inputs
before any approved deployment. The root declares a partial AzureRM backend,
so `terraform init` needs `-backend-config` settings, or `-backend=false` for
offline checks.

The root uses an operator-provided existing Azure Storage backend. Its
[operating guide](../../../infra/terraform/examples/container-registry/README.md#remote-state-in-existing-azure-storage)
specifies runtime backend inputs, Entra authentication, locking, state
migration and approval. The backend owner is TBD, and actual backend
initialisation and migration remain unverified. Protect state and plans and
never commit them. The [registry test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md) covered the registry. End-to-end
behaviour is unverified. Network, identity and release owners must supply
dependencies.

The backend guard checks current working backend metadata, not the backend
embedded in a saved plan. The plan scanner also cannot establish plan
provenance, state/backend identity or target subscription. Use a protected
plan just created by this root and independently verify its provenance and
target backend; do not apply an untrusted or stale plan. A fail-closed
saved-plan provenance workflow remains a gap; see the
[operating guide](../../../infra/terraform/examples/container-registry/README.md#backend-guard).

| Module input | Type / default | Constraint and reason |
| --- | --- | --- |
| `name` | String; required | Source validates 5–50 alphanumeric characters; operator must ensure global availability. |
| `location`, `resource_group_name` | Strings; required | Source rejects blank values; operator selects an approved location and existing resource group and verifies availability. |
| `tags` | Map of strings; required | Source requires non-blank `cost_centre`, `owner`, `environment`, `data_classification`; additional tags allowed. Approved values and sensitive content are not validated. |
| SKU, public access, admin, anonymous pull, bypass | Fixed in source; not inputs | Premium, disabled, disabled, disabled, `None` respectively. A variant requires engineering and architecture review. |

Module outputs are `id`, `name` and `login_server`; the root exposes
`registry_id` and `login_server`. External networking and identity owners
consume the ID as appropriate. The
[11 December Azure test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md)
verified these outputs and the standalone registry settings, while private
endpoint integration and client pulls remain unverified.

## Implementation variants

| Variant | When it fits | Status and impact |
| --- | --- | --- |
| Single-service root, offline checks | Validation without state, using `terraform init -backend=false` | The [registry test](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md) deployed a test copy of the root. |
| Single-service root with a backend | Shared state in an existing Azure Storage backend | In source; backend initialisation unverified. |
| Customer-managed key | A documented regulatory, contractual or risk requirement | Not supported. Needs a separate design before registry creation, coordinated with the repository owner. |
| Other SKU or network settings | None identified | Not supported; settings are fixed in source and a change needs engineering and architecture review. |

## Design considerations

| Domain | Consideration, trade-off or gap |
| --- | --- |
| Reliability | One registry, no replication or recovery configuration. Recovery targets are TBD. |
| Security | Fixed settings reduce exposure. The registry checks cover part of GR-001 but leave encryption and TLS untested. An unanswered Azure Policy finding is recorded below. |
| Cost Optimization | Premium and private networking incur cost; validate budget. |
| Operational Excellence | Define registry monitoring, audit review, retention, recovery and incident ownership before use. |
| Performance Efficiency | Validate pull capacity; demand and thresholds are TBD. |
| Identity | The component creates no identities or role assignments. |
| Network | The component creates no endpoint, DNS or routes. Bypass `None` also [affects trusted services and hosted builds](../../reference-architectures/containers/azure-container-registry-platform.md#effects-of-the-private-baseline). |
| Data | Image locks, purge and retention are not configured. See [release and artefact protection](../../reference-architectures/containers/azure-container-registry-platform.md#release-and-artefact-protection). |
| Operations | Use the [runbook](../../runbooks/acr.md), which is untested. |

## Requirement inheritance

The [standard](../../standards/container-registry.md) lists current IDs and
their earlier aliases. The component covers one registry. External owners
carry the remaining obligations through the [runbook](../../runbooks/acr.md).
Inherited requirements still need evidence. No exception is recorded.

| ID | Disposition | Owner and evidence needed |
| --- | --- | --- |
| ACR-STD-001 | Inherited | The module fixes the tier to Premium. Verify the planned and actual SKU. |
| ACR-STD-002 | Inherited | The network and registry owners provide the approved private endpoint separately. Check its connection and pull a known digest through it. |
| ACR-STD-003 | Inherited | The module disables public network access. Verify the live setting and test refusal from an external client. |
| ACR-STD-004 | Inherited | The module disables the administrator account. Check the actual setting and look for dependent build jobs before migration. |
| ACR-STD-005 | Inherited | The module disables anonymous pull. Verify the setting and a denied unauthenticated pull from a connected private client. |
| ACR-STD-006 | Inherited | The monitoring owner routes registry logs to Log Analytics and correlates a real login and repository event. The previous diagnostic attempt left this open. |
| ACR-STD-007 | Inherited | The registry owner verifies an Azure CanNotDelete lock. Terraform prevent_destroy alone leaves this obligation open. |
| ACR-STD-008 | Inherited | The module requires four nonblank resource tags. Inspect the plan and the actual tag set. |
| ACR-STD-009 | Inherited | The security owner sets the severity threshold. The build owner demonstrates the Defender for Cloud CLI image scan and a blocked release above the threshold. |
| ACR-STD-010 | Inherited | The security owner sets the blocking severity. The build owner makes the pipeline block the release. No pipeline is supplied. |
| ACR-STD-011 | Inherited | The build owner records the scan result against the scanned digest. No pipeline or release record is supplied. |
| ACR-STD-012 | Inherited | The release owner records the approval against the digest. No release process is supplied. |
| ACR-STD-013 | Inherited | The build owner makes a failed scan or missing report block the release. No pipeline is supplied. |
| ACR-STD-014 | Inherited | The build owner tests both failure cases and an allowed release. No release gate exists here. |
| ACR-STD-015 | Inherited | The module sets `network_rule_bypass_option` to `None` and assumes no trusted service is in use. If you need registry-side Defender scanning or Azure-managed import, this pattern does not provide it. That change needs engineering and architecture review. |
| ACR-STD-016 | Inherited | The module sets no permissions mode. The registry operator reads and records it ([Checks for other standard lines](../../runbooks/acr.md#checks-for-other-standard-lines)). |
| ACR-STD-017 | Inherited | The identity owner limits catalog listing. The module creates no role assignments ([Checks for other standard lines](../../runbooks/acr.md#checks-for-other-standard-lines)). |
| ACR-STD-018 | Inherited | The identity owner limits import rights. The module creates no role assignments ([Checks for other standard lines](../../runbooks/acr.md#checks-for-other-standard-lines)). |
| ACR-STD-019 | Inherited | The identity owner runs the pull, denied pull and denied push tests. None has been run here ([Checks for other standard lines](../../runbooks/acr.md#checks-for-other-standard-lines)). |
| ACR-STD-020 | Not followed | The module does not set the authentication-as-ARM policy, and no client is supplied to test. The registry owner tests every client before deciding to turn it off. |
| ACR-STD-021 | Inherited | The operator chooses `location`. The module does not check that the region has availability zones ([Checks for other standard lines](../../runbooks/acr.md#checks-for-other-standard-lines)). |
| ACR-STD-022 | Inherited | The security owner turns on the plan for the subscription. The module does not. With the bypass at `None`, registry-side scanning might not reach this registry (ACR-STD-015). The security owner records that risk ([Checks for other standard lines](../../runbooks/acr.md#checks-for-other-standard-lines)). |
| ACR-STD-023 | Inherited | The monitoring owner creates both alerts. No alert rule or action group is supplied ([Checks for other standard lines](../../runbooks/acr.md#checks-for-other-standard-lines)). |
| ACR-STD-024 | Not applicable | This pattern does not provide geo-replication. A workload that must keep pulling or pushing through a regional outage needs another design. |
| ACR-REQ-001 | Inherited | The platform owner publishes inputs, outputs, identity, network dependencies and support contacts for consumers. |
| ACR-REQ-003 | Inherited | The security owner checks service encryption at rest against the agreed baseline and records any required key ownership. |
| ACR-REQ-005 | Inherited | The release owner links the immutable digest to the source revision, builder and provenance evidence. |
| ACR-REQ-006 | Inherited | Service and workload owners agree acceptable content loss and time to restore usable pulls. |
| ACR-REQ-007 | Inherited | Measure concurrent pulls, latency and throttling against expected release and scale-out demand. The SKU alone cannot demonstrate capacity. |
| ACR-REQ-010 | Inherited | Release engineering verifies both tag and manifest protections on approved content. Track registry resource locks separately. |
| ACR-REQ-011 | Inherited | The governance owner checks resource tag values against the approved catalogue. |
| ACR-REQ-012 | Inherited | The DNS owner checks the registry and data names from each build, release and runtime network against the expected private addresses. |
| ACR-REQ-013 | Inherited | Client owners verify the negotiated connection, certificate chain and hostname against the transport baseline. |
| ACR-REQ-014 | Inherited | Identity owners test intended and prohibited operations for each build, release and runtime identity at its actual repository scope. |
| ACR-REQ-015 | Inherited | Release engineering compares the target digest to the approved source after every copy. Stop promotion on a mismatch. |
| ACR-REQ-016 | Inherited | Workload owners verify the deployed reference uses the approved digest where supported. Record any platform limitation. |
| ACR-REQ-017 | Inherited | The service owner reconciles purge rules and inventory with the approved retention period, including rollback content. |
| ACR-REQ-018 | Inherited | The recovery owner rehearses restoration in isolation and times a verified pull. Retain the source throughout. |
| ACR-REQ-019 | Inherited | The cost owner compares planned and actual registry, storage, transfer, endpoint and monitoring charges with the approved budget. |
| ACR-REQ-021 | Inherited | The service owner publishes the authority to lock, unlock, purge and change retention. Reconcile that authority with effective permissions. |
| ACR-REQ-022 | Inherited | The cost owner reconciles resource tags with actual cost reporting and investigates unmatched charges. |

## Guardrail lifecycle mapping

The [ACR control notes](../../../infra/policy-as-code/ACR.md) describe the limits of the registry checks.
The three original Azure Policy definitions offer Audit, Deny or Disabled and default to Audit.
The ACR-STD-004 and ACR-STD-005 definitions are Audit-only.
The repository assigns none of them. Azure
[evaluated the three original definitions](../../../infra/tests/azure/evidence-2026-12-25-policy.md) with the Audit effect.
Deny, ACR-STD-004 and ACR-STD-005 remain unverified in Azure.

An independent read-only security review reported that the legacy
[GR-002 definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json)
uses `notEquals false` for `adminUserEnabled`. With a Deny effect, this may
deny a request that omits the admin property, even if an Azure default would
otherwise apply. This omission/default behaviour is **unverified**, not an
observed Azure outcome, and the finding is **unanswered**. The reviewer ran no
tests. Before assignment, the policy owner must evaluate omitted, explicitly
false and explicitly true values in non-production Azure across supported API
versions, including the intended effect and request paths; record results and
resolve the finding.

| Requirement | Checkov | OPA and unit tests | Azure Policy definition, assignment and effect | Gap and owner |
| --- | --- | --- | --- | --- |
| [GR-001](../../standards/all-resources/GR-001-network-isolation.md): public access off; controlled private paths and DNS | [CKV_AAC_ACR_001](../../../infra/policy-as-code/checkov/acr/GR_001_acr_public_access.py): public access only | [GR-001](../../../infra/policy-as-code/opa/acr/GR_001.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego): public access only | [Definition](../../../infra/policy-as-code/azure-policy/acr/GR-001-acr-public-access.json); no assignment or evaluated effect | Network/policy owners: endpoint, approval, DNS, routing and flows are not checked. |
| [GR-002](../../standards/all-resources/GR-002-encryption-and-tls.md), encryption and TLS | None | None | None for encryption or TLS | Security and policy owners must verify encryption, CMK requirements and TLS. |
| [ACR-STD-004](../../standards/container-registry.md), admin account disabled | [CKV_AAC_ACR_STD_004](../../../infra/policy-as-code/checkov/acr/ACR_STD_004.py) | [ACR-STD-004](../../../infra/policy-as-code/opa/acr/ACR_STD_004.rego), [tests](../../../infra/policy-as-code/opa/acr/ACR_STD_004_test.rego) | [Admin account](../../../infra/policy-as-code/azure-policy-requirements/acr/ACR-STD-004-admin.json) | Security and platform owners must verify managed identities, roles and effective access separately. |
| ACR-STD-004, legacy admin check | [CKV_AAC_ACR_002](../../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py) | [GR-002](../../../infra/policy-as-code/opa/acr/GR_002.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego) | [Legacy admin account](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json) | Policy owners retain both checks during migration. Count the admin setting once. |
| [ACR-STD-005](../../standards/container-registry.md), anonymous pull disabled | [CKV_AAC_ACR_STD_005](../../../infra/policy-as-code/checkov/acr/ACR_STD_005.py) | [ACR-STD-005](../../../infra/policy-as-code/opa/acr/ACR_STD_005.rego), [tests](../../../infra/policy-as-code/opa/acr/ACR_STD_005_test.rego) | [Anonymous pull](../../../infra/policy-as-code/azure-policy-requirements/acr/ACR-STD-005-anonymous-pull.json) | Platform owners must test an unauthenticated pull from a connected client. |
| [GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md): required meaningful tags | [CKV_AAC_ACR_003](../../../infra/policy-as-code/checkov/acr/GR_003_acr_tags.py): four keys, non-blank values | [GR-003](../../../infra/policy-as-code/opa/acr/GR_003.rego), [tests](../../../infra/policy-as-code/opa/acr/acr_test.rego): four keys, non-blank values | [Definition](../../../infra/policy-as-code/azure-policy/acr/GR-003-acr-tags.json): missing and empty comparisons; no assignment or evaluated effect | Governance/policy owners: Azure whitespace behaviour, approved or sensitive values and other resources are not verified; verify actual tags and cost allocation. |

The module, Checkov and OPA source checks reject whitespace-only required
values; non-blank values with surrounding whitespace can pass. This does
not establish meaningful or approved values, and Checkov also rejects strings
containing `${` as potentially unresolved. The unchanged Azure Policy
definition has no explicit whitespace-only comparison; its actual whitespace
behaviour is unverified in Azure. The policy owner must test it before reliance.
Azure tag-key matching differs in case sensitivity from Terraform checks.
Checkov source scans cannot resolve `var.tags`; an empty scan is not
compliance evidence.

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
For every expected registry, the scanner requires five results from Checkov and five from OPA.
Both engines check the admin setting twice during migration.
Skipped or failed checks, OPA denials, missing tools or unexpected results fail the scan.
Protect plan content and use trusted executables from an appropriately
initialised working directory. See [ACR control notes](../../../infra/policy-as-code/ACR.md)
for commands and limitations.

The scanner covers only the partial ACR checks above, not full guardrail
enforcement, other resources or Azure Policy assignment. It cannot verify
saved-plan provenance, backend, target subscription or deployment.

Run shift-left checks on the configuration under review and OPA
unit tests before deployment; verify policy assignment and effect at the
intended scope, and monitor compliance and drift after deployment. Checks may
not prove DNS, TLS clients, meaningful values or digest workflows. Owners must
manually verify those controls and record exceptions, compensations, approver,
review and expiry in accordance with each guardrail.

## Tests and validation

The following historical results from 8 December 2026 predate the five checks per engine.

| Check | Tag engineer report | Requester independent rerun |
| --- | --- | --- |
| Scanner unit tests | 16 passed | 16 passed on that working tree using `python3 -m unittest discover -s infra/policy-as-code/acr/tests -v` |
| Checkov tests | 3 passed; whitespace fixture failed as expected | 3/3 Python unit tests passed using `python -m unittest discover -s infra/policy-as-code/checkov/tests -v` in a temporary virtual environment |
| OPA tests | 11 passed | 11/11 passed using `opa test infra/policy-as-code/opa/acr -v` with a temporary OPA binary |
| Terraform mock tests | 8 passed | Not reported |

Historical reports from earlier on 2026-12-08: engineering reported scanner
14/14, Checkov Python 2/2, OPA 8/8, Terraform mock module 6/6 and root 1/1
passing. The requester reported independent reruns of scanner 14/14 and
backend-guard 8/8 passing. These are not the latest tag test
results.

The 8 December report described local reruns on the working tree.
The temporary tools are not retained. No commit or tested revision was
provided for them; the engineer's commands and tested revision, and retained
artefacts, remain outstanding. The scanner tests and mocks do not establish
that a real saved plan, backend or Azure resource was checked. Those reruns did not test the Azure backend, a deployment or assigned policies.
The security review finding and integration validation remain unresolved.

The [11 December kit](../../../infra/tests/azure/container-registry/evidence-2026-12-11.md)
verified a single registry. The [12 December diagnostics exercise](../../../infra/tests/azure/container-registry/evidence-2026-12-12-diagnostics.md)
stopped before login. It supplied no evidence of private pulls or log delivery.

| Requirement | Required positive and negative validation | Owner |
| --- | --- | --- |
| Registry contract | Review reported mock results; inspect plan and deployed resource for one Premium registry, public access, admin and anonymous pull disabled and bypass `None`; test invalid inputs. | Terraform engineer |
| GR-001 | Resolve registry and data endpoints and reach the registry from approved client networks; verify public and unapproved paths are denied. | Network/platform owners |
| GR-002 | Verify deployed encryption and approved TLS across actual paths. Minimum TLS behaviour remains unverified. | Security/platform owners |
| ACR-STD-004 and ACR-STD-005 | Verify intended identity access and denial of unauthorised access, including anonymous pulls. | Security/platform owners |
| GR-003 | Verify four effective tags and approved values; test missing, empty and whitespace-only values in Azure Policy and reconcile cost reporting. | Governance and policy owners |
| Lifecycle controls | Test each Checkov check, OPA policy and unit test, and Azure Policy definition, assignment and effect against compliant and non-compliant cases. | Policy engineer |
| Release integration | Assess and approve any import bypass or test an alternative; record source and destination digests, reject mismatch, and demonstrate runtime pull by approved digest. Test authorisation and failure handling. | Build/release, security and workload owners |

## Operations

Use the [private access checks](../../../docs/architecture/network-foundations/private-connectivity-checks.md)
for endpoint approval, private pulls and correlated login events.
Define registry monitoring, audit review, retention, recovery and incident
ownership before use. Test lock and unlock authority and cleanup effects
before relying on image locks; see
[release and artefact protection](../../reference-architectures/containers/azure-container-registry-platform.md#release-and-artefact-protection).
An exception to a guardrail requires the documented approval and review
process.

Coordinate through the repository owner with Terraform, policy, security and
operational owners to obtain final test evidence and resolve the review finding
and integration validation. Update evidence, control gaps and readiness only
after review.

## Known limitations

- One registry only; no additional registries, geo-replication, networking,
  DNS, role assignments, pipelines or runtime.
- No CMK support. Assess any CMK requirement before registry creation.
- No minimum TLS version is set or verified.
- Guardrail checks are partial and no Azure Policy is assigned.
- The legacy GR-002 admin policy finding is unanswered.
- The module sets `prevent_destroy`, so `terraform destroy` fails for the
  registry. This does not stop deletion outside Terraform, or after the module
  block is removed. The module has no delete lock input, and image locks do not
  protect the registry from deletion. See
  [Protect the registry from deletion](../../runbooks/acr.md#protect-the-registry-from-deletion).
- No fail-closed saved-plan provenance workflow.
- The registry kit ran in Azure. End-to-end release validation is still outstanding.
- Image builds need another route; neither an agent pool nor a firewall rule is
  supplied. Image scanning runs in your build pipeline (ACR-STD-009). No pipeline
  is supplied.
- The module does not set the repository permission mode, ARM-audience token
  policy, artefact export policy, untagged-manifest retention or soft delete.
  No input exposes them; deployed values are unverified. Decide them using
  [identity and access](../../reference-architectures/containers/azure-container-registry-platform.md#identity-and-access),
  [export](../../reference-architectures/containers/azure-container-registry-platform.md#promotion-and-encryption-assessment),
  [release protection](../../reference-architectures/containers/azure-container-registry-platform.md#release-and-artefact-protection) and
  [recovery](../../reference-architectures/containers/azure-container-registry-platform.md#recovery). A change needs engineering and architecture
  review.

### Promotion gap for network-restricted registries

This module fixes `network_rule_bypass_option` to `None`, so Azure-managed
[ACR import](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-import-images)
involving this restricted registry is blocked under the baseline. Neither an
authorised bypass change nor an external controlled copy is provided or
validated by this pattern. See the
[platform assessment](../../reference-architectures/containers/azure-container-registry-platform.md#promotion-and-encryption-assessment)
for import limits, options, exception requirements and owners.

## Related artefacts and sources

- Operating and example documents: [runbook](../../runbooks/acr.md),
  [sample workload design](../../workload-designs/acr-sample.md),
  [resource standard](../../standards/container-registry.md).
- [Platform reference architecture](../../reference-architectures/containers/azure-container-registry-platform.md);
  [workload-oriented reference](../../reference-architectures/containers/private-acr-image-release.md);
  [Container Registry standard](../../standards/container-registry.md).
- [ADR-0002, Recommended](../../standards/decisions/0002-immutable-container-promotion-acr.md);
  [ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md).
- Microsoft Learn: [ACR overview](https://learn.microsoft.com/azure/container-registry/container-registry-intro),
  [HTTPS support](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-intro#container-registry-security-and-access),
  [private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints),
  [image import](https://learn.microsoft.com/azure/container-registry/container-registry-import-images),
  [ACR authentication](https://learn.microsoft.com/azure/container-registry/container-registry-authentication),
  [ACR encryption and keys](https://learn.microsoft.com/en-us/azure/container-registry/tutorial-customer-managed-keys),
  [role assignment mode](https://learn.microsoft.com/azure/container-registry/container-registry-rbac-built-in-roles-overview),
  [service tiers](https://learn.microsoft.com/azure/container-registry/container-registry-skus),
  [SKU features](https://learn.microsoft.com/azure/container-registry/container-registry-skus#sku-features-and-limits),
  [image locks](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-image-lock),
  [image tagging](https://learn.microsoft.com/azure/container-registry/container-registry-image-tag-version),
  [Private Endpoint DNS](https://learn.microsoft.com/azure/private-link/private-endpoint-dns).
- Evidence-verifier findings supplied on 2026-12-08 verify the specific
  Private Link, private DNS, public-access separation, import bypass,
  at-rest encryption, HTTPS support and lock statements, in this pattern or
  the platform reference architecture, against the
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
