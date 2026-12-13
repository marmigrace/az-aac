---
type: guardrail
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# GR-004 Identity and authentication

Disabling keys can interrupt clients. The service owner must identify each caller and prove its replacement access before cutover.

## Requirement

Protect every management and workload operation with an authorised identity.
Use Microsoft Entra ID and managed identities where supported. Require strong authentication for people and multifactor authentication for privileged users.
Disable unnecessary local accounts, shared credentials and anonymous access. Never expose protected data anonymously.
The identity owner must remove obsolete grants and credentials when a caller retires.

Use the service standard for any permitted fallback.
Record the client, reason, accountable approver, minimum rights, monitoring, compensating controls, expiry and migration owner.
Protect fallback credentials under [GR-006](GR-006-secrets-and-keys.md).
An expired or unapproved exception blocks release. These checks do not grant exceptions.

## Checks and limits

The [coverage register](coverage.yaml) links the plan checks and proposed Azure audits.

| Resource | Required setting | Verify separately |
| --- | --- | --- |
| [AI Search](../ai-search.md) | Disable key authentication for the identity-only profile. | Test index and document permissions. |
| [Foundry](../microsoft-foundry.md) | Disable local authentication on the AIServices account. | Verify each project's identity and dependency grants. |
| [Event Hubs](../event-hubs.md) and [Service Bus](../service-bus.md) | Disable namespace shared access signature authentication. | Check shared access rules separately under GR-002 during migration. |
| [Blob Storage](../blob-storage.md) | Disallow Shared Key and anonymous blob access at account level. | Verify container permissions and delegated tokens. |
| [Container Registry](../container-registry.md) | Use the [existing checks](../../../infra/policy-as-code/ACR.md) for ACR-STD-004 and ACR-STD-005. | Verify repository permissions and test pulls. |

Count a setting once. GR-002 also checks both namespace authentication flags and the registry administrator flag.
Those flags provide identity evidence only. Keep both checks active during migration. Investigate conflicting results.

## Verification

1. Compare the saved plan's managed targets with the expected checks. Require explicit settings. Stop on unknown values, missed targets or skipped checks.
2. For an authorised lab, check the effective settings and exercise one allowed identity and one unauthorised caller.
3. Verify that retired credentials and anonymous requests cannot access protected data. Record the operation, result and audit event without credentials.
4. Stop the release if a forbidden request succeeds. Revoke exposed access, rotate affected credentials and retest.

The new plan rules cover the listed AzureRM resource types. The proposed Azure Policy definitions only audit configuration.
Verify alias behaviour and scope in Azure before assignment. Neither configuration nor a missing denial proves successful identity enforcement.

## Mapping

These repository decisions contribute to the National Institute of Standards and Technology (NIST)
[Cybersecurity Framework 2.0](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) outcomes PR.AA-01 and PR.AA-03.
Relevant [NIST SP 800-53 Revision 5](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf) controls include IA-2, IA-5, IA-9 and AC-3.
See the Microsoft cloud security benchmark v1 [IM-1 and IM-3](https://learn.microsoft.com/security/benchmark/azure/mcsb-identity-management).
The flags alone cannot establish compliance.
