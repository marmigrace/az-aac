---
type: guardrail
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# GR-002: Encryption and TLS

## Requirement

Protect data at rest and in transit using encryption appropriate to its
sensitivity and applicable obligations. Configure service endpoints under the
workload's control to use an approved, secure TLS baseline.

## Required controls

- Use the encryption-at-rest capability provided by the Azure service for
  stored workload data. Confirm the selected service, data paths, and
  configuration meet the workload's security and compliance requirements.
- Use customer-managed keys only where a documented regulatory, contractual,
  or risk requirement calls for them and the service supports the required
  design. Document key ownership, access, rotation, recovery, and availability
  responsibilities before adoption.
- Protect data in transit across external and internal connections using TLS
  or another approved encrypted transport appropriate to the protocol.
- For Azure workload-to-service authentication, prefer managed identities
  where the workload and target service support them. If they are not
  supported, document the limitation and approved secure fallback. The
  fallback must use least privilege, store credentials in an approved managed
  secret store, restrict access, and define rotation and monitoring; do not
  embed static keys in code or unprotected configuration.
- For configurable TLS endpoints, set the minimum protocol version to the
  organisation-approved baseline (TLS 1.2 or higher where supported). Do not
  enable obsolete protocol versions or weak cipher configurations.
- Where a dependency or service cannot meet the baseline, document the
  affected data and path, compensating controls, accountable approver, and
  review or expiry date.
- Avoid placing secrets or key material in source code, logs, or unprotected
  configuration.

## Evidence and operations

Record the service encryption configuration, TLS endpoint settings, and any
approved exceptions. Test externally reachable and service-to-service
endpoints for the intended protocol baseline. Assign operational ownership for
key lifecycle, certificate renewal, configuration drift, and incident
response where those responsibilities apply.

This is an architecture requirement, not evidence that matching automated
checks or Azure Policy definitions are present. Implementation owners must
align those controls with GR-002.

Automated checks are partial and cover only some services. The
[coverage register](coverage.yaml) records what each one checks and misses,
including minimum TLS 1.2 checks for PostgreSQL flexible server and Event Hubs.
It records no automated encryption-at-rest check.

Azure Container Registry has no automated encryption or TLS check here.
The [registry standard](../container-registry.md) uses ACR-STD-004 for the
local administrator account and ACR-STD-005 for anonymous pull.
The legacy
[Checkov check](../../../infra/policy-as-code/checkov/acr/GR_002_acr_admin.py),
[OPA policy](../../../infra/policy-as-code/opa/acr/GR_002.rego) and
[Azure Policy definition](../../../infra/policy-as-code/azure-policy/acr/GR-002-acr-admin.json)
retain the GR-002 label during the [transition](../../../infra/policy-as-code/ACR.md).
Count those results only against the administrator flag. Keep ACR-REQ-003
and ACR-REQ-013 open for encryption at rest and in transit.

## Assumptions and limitations

Azure services differ in supported protocols, encryption options, and
responsibility boundaries. Validate the selected service's current
documentation and configuration; this guardrail does not promise that every
service exposes customer-configurable encryption or TLS settings. Customer-
managed keys add operational dependencies and are not assumed to be required
for every workload.

**Warning: Azure Disk Encryption retires on 15 September 2028.** Microsoft
states that disks using it then fail to unlock after a reboot
([Azure encryption overview](https://learn.microsoft.com/azure/security/fundamentals/encryption-overview)).
Do not use it for new designs, and migrate existing disks before that date.

## Related artefacts and sources

- Domains: all; apply according to service capability and
  workload data flows.
- ADR: [ADR-0001: Hub-spoke and Private Link networking](../decisions/0001-hub-spoke-private-link-networking.md);
  [ADR-0002: Immutable container promotion with Azure Container Registry](../decisions/0002-immutable-container-promotion-acr.md).
- Microsoft Learn: [Azure encryption overview](https://learn.microsoft.com/azure/security/fundamentals/encryption-overview).
- Microsoft Learn: [What are managed identities for Azure resources?](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/overview).
