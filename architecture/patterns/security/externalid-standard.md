---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Separate customer sign-in from workforce administration

Guidance version 0.1, 13 December 2026. Proposed owner is the security service owner. Azure tests have not run for this profile.

**A tenant or issuer change can disconnect existing customers. Preserve the customer identifier mapping and recovery method.**

## Use this pattern?

Use a dedicated external tenant, a single customer user flow and separate client and resource registrations. The application presents the issued token to the API.
[The selected country or region cannot be changed](https://learn.microsoft.com/en-us/entra/external-id/customers/how-to-create-external-tenant-portal).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md) and the [reference architecture](../../reference-architectures/security/microsoft-entra-external-id-platform.md) to check fit.
You need identity for consumers or business customers.

| Outside this profile | Decision |
| --- | --- |
| You need workforce identity or Azure access, or partner (B2B guest) collaboration, which the design does not yet cover. | Revisit the service choice with the workload owner before committing capacity. |

Estimate monthly active users and external identity extensions against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm tenant location, recovery contacts, redirect addresses, issuer and API audience. Register only the approved callback. | Security service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

A tenant or issuer change can disconnect existing customers. Preserve the customer identifier mapping and recovery method.
[The resource server validates access tokens](https://learn.microsoft.com/en-us/entra/identity-platform/access-tokens).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Separate customer sign-in from workforce administration. The service owner checks the scope and operations checks the outcome.](../../diagrams/security-externalid-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/security-externalid-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm tenant location, recovery contacts, redirect addresses, issuer and API audience. Register only the approved callback.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Confirm tenant location, recovery contacts, redirect addresses, issuer and API audience. Register only the approved callback.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Use a dedicated external tenant, a single customer user flow and separate client and resource registrations. The application presents the issued token to the API.
4. Use a synthetic customer to sign in. Submit a token intended for a different test API and expect rejection. Keep tokens out of evidence.
5. If a custom-domain web application firewall is required, test the protected route and attempt direct access through the default domain (EID-STD-002). Stop if bypass prevention is unproven. If blocking is unsupported, require the named risk owner, scope, compensating controls, expiry and a dated bypass test. Retest before expiry. This pattern records no exception. Keep the optional proxy variant blocked until its support and header-handling evidence is resolved in the reference architecture.

## Requirement inheritance

Apply the [resource standard](../../standards/entra-external-id.md) at the stated level. The [operating procedure](../../runbooks/entra-external-id-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| EID-STD-001 | Inherited | [Operator check 001](../../runbooks/entra-external-id-operations.md) applies. Review hosted or custom routes, registered redirects and approved client flows. |
| EID-STD-002 | Inherited | Build step 5 applies under the condition in the standard. Test both paths. Unsupported blocking needs the named risk owner, compensating controls, expiry and dated bypass test before any approved exception can be relied on. |
| EID-STD-003 | Inherited | [Operator check 003](../../runbooks/entra-external-id-operations.md) applies. Inspect tenant type and app registration scope. |
| EID-STD-004 | Inherited | [Operator check 004](../../runbooks/entra-external-id-operations.md) applies. Review tenant boundaries, credentials, roles and release paths. |
| EID-STD-005 | Inherited | [Operator check 005](../../runbooks/entra-external-id-operations.md) applies. Test the actual authentication method and approach, including emergency access. |
| EID-STD-006 | Inherited | [Operator check 006](../../runbooks/entra-external-id-operations.md) applies. Review standing and activated roles, emergency access and denied privileged operations. |
| EID-STD-007 | Inherited | [Operator check 007](../../runbooks/entra-external-id-operations.md) applies. Test signature, issuer, expiry, audience, tenant and required scope or role. |
| EID-STD-008 | Inherited | [Operator check 008](../../runbooks/entra-external-id-operations.md) applies. Test allowed and denied requests across distinct customer accounts and inadequate permissions. |
| EID-STD-009 | Inherited | [Operator check 009](../../runbooks/entra-external-id-operations.md) applies. Inspect registrations and app artefacts for secrets or private keys. |
| EID-STD-010 | Inherited | [Operator check 010](../../runbooks/entra-external-id-operations.md) applies under the condition in the standard. Review access, credential type, rotation and expiry alerts. |
| EID-STD-011 | Inherited | [Operator check 011](../../runbooks/entra-external-id-operations.md) applies. Test degraded dependency behaviour and timeouts without bypassing access checks. |
| EID-STD-012 | Inherited | [Operator check 012](../../runbooks/entra-external-id-operations.md) applies. Record configuration reconstruction, permitted recovery data, re-registration and account re-linking. |
| EID-STD-013 | Inherited | [Operator check 013](../../runbooks/entra-external-id-operations.md) applies. Test log availability, retention, alerts and access to customer records. |
| EID-STD-014 | Inherited | [Operator check 014](../../runbooks/entra-external-id-operations.md) applies. Test supported bot, rate and fraud controls and measure false positives. |
| EID-STD-015 | Inherited | [Operator check 015](../../runbooks/entra-external-id-operations.md) applies. Record API or SDK support for sign-in, MFA, passkeys and recovery where used. |
| EID-STD-016 | Inherited | [Operator check 016](../../runbooks/entra-external-id-operations.md) applies. Review the privacy and residency decision against the tenant creation setting. |
| EID-STD-017 | Inherited | [Operator check 017](../../runbooks/entra-external-id-operations.md) applies. Compare peak requests, SMS, tenant charges and dependency costs. |

## Run it

If sign-in succeeds but the API refuses access, compare issuer, audience, scopes and clock with the API configuration.
Use the [recovery procedure](../../runbooks/entra-external-id-operations.md). Restore the prior application registration settings and user flow association. Verify a returning customer maps to the same account before reopening enrolment.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/externalid-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
