---
type: workload-design
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Sample design: private registry for an order status service

Fictitious workload for illustration. Not deployed or tested.

## Workload

A containerised "order status" web service. It is built once, promoted through
test and production, and pulled by a runtime that is not chosen here. Data
classification, region, demand, availability and recovery targets, and budget
are **TBD**.

## Composition

| Part | How the sample uses it | Supplied by |
| --- | --- | --- |
| [Private ACR pattern](../patterns/containers/private-acr.md) | One registry for the workload's images; both stages use the same registry, so no copy is needed | Pattern, buildable. Single-service registry kit tested on [2026-12-11](../../infra/tests/azure/container-registry/evidence-2026-12-11.md), private endpoint, DNS, client pulls and this workload design remain untested |
| [Terraform example root](../../infra/terraform/examples/container-registry/README.md) | Deploys the registry module only | Repository example |
| Private endpoint, DNS, routes | Build and runtime paths; addresses TBD | Network owner, not implemented |
| Identities and roles | Separate push and pull identities | Identity owner, not implemented |
| Build agent and scanning | A client with line of sight; Defender for Cloud CLI scan before release, not implemented | Build and security owners |
| Release | Records digest and provenance, deploys by digest | Release owner, not implemented |

The baseline blocks trusted services, including Defender for Cloud, and
`az acr build` does not work without a dedicated agent pool or a firewall
option
([private endpoints](https://learn.microsoft.com/en-us/azure/container-registry/container-registry-private-endpoints)).
Neither suits this baseline by default:

- [Dedicated agent pools](https://learn.microsoft.com/en-us/azure/container-registry/tasks-agent-pools)
  are in preview, available only in some regions and billed on pool allocation.
- The firewall option allows the public IPv4 ranges of the regional registry
  service tag. The module disables public network access, so this option is
  incompatible with the baseline and would weaken it.

Recommended: build on a self-hosted build agent with line of sight to the
private endpoint.

### Inputs

| Input | Sample value |
| --- | --- |
| `subscription_id` | Supplied at runtime; never committed |
| `name` | TBD; globally unique |
| `resource_group_name` | TBD; existing |
| `location` | TBD |
| `tags` | `cost_centre`, `owner`, `environment`, `data_classification`: approved values TBD |

## Requirement traceability

"Inherited" means the design takes the requirement on. It does not mean the
requirement is met. No exception is recorded.

| Requirement | Treatment | How, and what is open |
| --- | --- | --- |
| ACR-STD-001 | Inherited | Premium tier fixed in the module |
| ACR-STD-002 (replaces ACR-REQ-002) | Inherited | External endpoint and routes; untested |
| ACR-STD-003 (replaces ACR-REQ-008) | Inherited | Public network access off, fixed in the module |
| ACR-STD-004 (replaces ACR-REQ-009) | Inherited | Admin account disabled, fixed in the module |
| ACR-STD-005 (replaces ACR-REQ-020) | Inherited | Anonymous pull disabled, fixed in the module |
| ACR-STD-006 | Inherited | Resource log diagnostic setting open. Example has no diagnostic wiring |
| ACR-STD-007 | Inherited | CanNotDelete lock open. Not set by the example |
| ACR-STD-008 (replaces ACR-REQ-004) | Inherited | Module tag validation and ACR checks |
| ACR-STD-009 | Inherited | Defender for Cloud CLI scan in the build pipeline. Not implemented |
| ACR-REQ-001 | Inherited | Pattern interface; consumer agreement open |
| ACR-REQ-003 | Inherited | Service-managed encryption; baseline approval open |
| ACR-REQ-005 | Inherited | Digest and provenance record; not implemented |
| ACR-REQ-006 | Inherited | Recovery objectives open |
| ACR-REQ-007 | Inherited | Demand and performance criteria open |
| ACR-REQ-010 | Inherited | Lock tag and manifest manually |
| ACR-REQ-011 | Inherited | Catalogue open |
| ACR-REQ-012 | Inherited | External private DNS; untested |
| ACR-REQ-013 | Inherited | TLS baseline open |
| ACR-REQ-014 | Inherited | Roles open; not implemented |
| ACR-REQ-015 | Inherited | Does not arise while one registry is used and nothing is copied |
| ACR-REQ-016 | Inherited | Runtime not chosen; deployment by digest untested |
| ACR-REQ-017 | Inherited | Retention period open |
| ACR-REQ-018 | Inherited | Recovery design and exercise open |
| ACR-REQ-019 | Inherited | Budget open |
| ACR-REQ-021 | Inherited | Authority open; review purge tasks |
| ACR-REQ-022 | Inherited | Reconciliation open |

## Validation steps

None of these has been run for this design.

1. Run `terraform init -backend=false -lockfile=readonly`,
   `terraform validate` and `terraform test` in
   `infra/terraform/examples/container-registry/`, and `terraform test` for the
   module.
2. Run the local checks in the [ACR control notes](../../infra/policy-as-code/ACR.md).
3. Scan the saved plan with the mandatory plan scanner.
4. After separate authorisation, deploy to non-production and test approved and
   denied paths, DNS, identities, TLS and effective tags.
5. Test digest-based release, lock and unlock, and recovery.

Operate it using the [ACR runbook](../runbooks/acr.md).

## Open items

- Runtime, region, targets, budget and owners.
- Private endpoint, DNS and identity implementation.
- Build agent, and the image scan pipeline and severity threshold.
- The [GR-002 Azure Policy finding](../patterns/containers/private-acr.md#guardrail-lifecycle-mapping)
  and [ACR policy handover](../standards/control-mappings/acr-handover.md)
  before any assignment.
- Minimum TLS version, which is unverified.
- [ADR-0002](../standards/decisions/0002-immutable-container-promotion-acr.md) is Recommended, not Accepted.
