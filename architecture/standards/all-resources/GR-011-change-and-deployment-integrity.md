---
type: guardrail
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# GR-011 Change and deployment integrity

## Requirement

The release owner must authorise the exact change, dependencies and artefacts used for deployment.
Reject altered or unevaluated plans. Replacing a revision can interrupt traffic. A rollback can restore vulnerable code or encounter incompatible data.

## Required controls

1. Restrict who may build, approve and deploy. Verify dependency integrity, build provenance, test results and the intended target against independent release records.
2. Bind each decision to the saved plan digest, revision, inputs, policy version, target and purpose. Keep plans and decision records access controlled.
3. Repeat checks for every new plan, including retries, drift repair, rollback and teardown. Review deletions and lock removal separately.
4. Require an accountable approver, compensating controls, exact scope and expiry for any alternative procedure. An expired decision cannot authorise a different artefact.

## Pilot and limits

For [ACR-REQ-016](../container-registry.yaml), check each regular image in the [Container Apps module](../../../infra/terraform/modules/containers/container-apps/README.md).
The owner supplies an independent list of approved registry and repository names with their [manifest digests](https://learn.microsoft.com/azure/container-registry/container-registry-image-tag-version).
Use full lower-case references of the form `registry.azurecr.io/repository@sha256:<64 hexadecimal characters>` within this module's naming limits.

- Pass a non-empty JSON array in `AAC_APPROVED_IMAGES` for Checkov. Load the same list under `data.aac.approvedImages` from a protected Open Policy Agent (OPA) data file.
- Reject absent or malformed lists, unsupported init containers, unknown images and tag-only references. Check all sidecars. Stop on skipped checks or an empty inventory.
- The [Azure audit candidate](../../../infra/policy-as-code/azure-policy/container-apps/GR-011-images.json) compares regular containers against `approvedImages`.
  Validate the list first. Test the [array aliases](https://learn.microsoft.com/azure/governance/policy/how-to/author-policies-for-arrays) and case handling before any assignment.

The checks cannot authenticate the list, validate a signature, establish pull permissions or authorise a plan.
The Azure candidate excludes init containers. Other resource types, providers and jobs need separate checks.

## Evidence and operations

1. After separate approval, compare every running container in the active revision with the release manifest. Include sidecars and verify cold starts.
2. In an isolated test, replace one reference with another digest. Confirm detection and record the affected revision and decision.
3. Stop promotion on a mismatch. Recheck the previous revision's approval, dependencies and data compatibility before routing traffic back. Retain redacted decision and rollback records.

## Control contribution

Checking release identity contributes to [NIST CSF 2.0 ID.RA-09](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) and [Microsoft cloud security benchmark v1 DS-2](https://learn.microsoft.com/security/benchmark/azure/mcsb-devops-security).
For [NIST SP 800-53 Rev. 5 CM-3 and SI-7](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf), retain approval and integrity evidence beyond the image reference.
