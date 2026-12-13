---
type: guardrail
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# GR-010 Data protection and approved locations

## Requirement

The data owner must approve where each data class can be stored, processed, copied and recovered before release.
Include temporary files, logs, backups, training data and service-managed transfers.
A resource location alone cannot establish where data travels.
Moving a resource may require replacement. Deleting a copy before recovery and retention checks can lose data.

## Required controls

1. Classify the data and document the authorised flows, service features and jurisdictions. Record the owner, retention period, legal holds and disposal method.
2. Check each destination against the approved boundary. Apply [network isolation](GR-001-network-isolation.md) and [encryption](GR-002-encryption-and-tls.md) along the path.
3. Block an unknown or unapproved path. Record any permitted alternative with the data owner's decision, compensating controls, scope and expiry. No exception overrides a binding obligation.

## Pilot and limits

The [AI services module](../../../infra/terraform/modules/ai/ai-services/README.md) creates a Document Intelligence account.
For [AIS-STD-005](../ai-services.yaml), evaluate every AzureRM cognitive account in the selected plan against one workload's approved region codes.
Use separate plans for different boundaries. Neither the account kind nor a Terraform variable grants approval.

- Pass a non-empty JSON array of lower-case region codes in `AAC_ALLOWED_LOCATIONS` for Checkov.
- Load the same array from a protected data file under `data.aac.allowedLocations` for Open Policy Agent (OPA).
- Supply that array as `allowedLocations` for the [Azure audit candidate](../../../infra/policy-as-code/azure-policy/ai-services/GR-010-location.json).
  Check the [location comparison](https://learn.microsoft.com/azure/governance/policy/samples/pattern-fields) against the intended scope before any assignment.

Keep the list outside the plan. Reject malformed values, empty inventories and skipped checks.
The plan checks do not inspect other providers or establish whether Azure supports the requested region.

## Evidence and operations

1. After separate authorisation, compare the actual account location with the approved list. Test a disallowed value on an isolated fixture.
2. Trace one synthetic request per approved operation. Verify the processing location, storage, outbound dependencies and logs against the service terms and observed destinations.
3. Check retention and a permitted deletion with the records owner. Preserve the approval version, test time, service version and redacted results.
4. Stop transfers after unexpected routing. Preserve evidence and escalate to the data owner before moving or removing data.

## Control contribution

The flow inventory supports [NIST CSF 2.0 ID.AM-03](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) and classification supports [Microsoft cloud security benchmark v1 DP-1](https://learn.microsoft.com/security/benchmark/azure/mcsb-data-protection).
The location check limits one destination. [NIST SP 800-53 Rev. 5 AC-4](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf) still needs evidence of controls over actual information flows.
