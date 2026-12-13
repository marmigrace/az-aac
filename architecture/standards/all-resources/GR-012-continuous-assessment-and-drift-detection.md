---
type: guardrail
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# GR-012 Continuous assessment and drift detection

## Requirement

The service owner must detect unauthorised changes, failed controls and stale evidence.
A repair can replace resources or erase the evidence needed to investigate. Preserve observations and review the repair plan first.

## Required controls

1. Define the expected inventory, tested revision, configuration, assessment interval, maximum evidence age and response owner for each service.
2. Compare deployed settings with the approved baseline after changes and at the agreed interval. Detect missing assessments and unexpected additions or deletions.
3. Route differences to a named owner. Record the response deadline, investigation, approved remediation and independent recheck before closing the finding.
4. Block reliance on missing or stale evidence. Document any alternative assessment with its risk owner, scope, compensating checks and expiry.

## Pilot and limits

The [Azure SQL module](../../../infra/terraform/modules/data/azure-sql/README.md) requests [express vulnerability assessment](https://learn.microsoft.com/azure/defender-for-cloud/sql-azure-vulnerability-assessment-enable).
Checkov and Open Policy Agent (OPA) require this flag for planned AzureRM logical servers under [SQL-STD-007](../azure-sql.yaml).
OPA also reports a missing or disabled setting in supplied Terraform drift records, even when the proposed change restores it.
Checkov evaluates the proposed configuration only. Absence of drift records cannot establish a fresh comparison.

The [Azure audit candidate](../../../infra/policy-as-code/azure-policy/azure-sql/GR-012-assessment.json) uses the database assessment identifier from Microsoft's [SQL server vulnerability assessment policy](https://learn.microsoft.com/azure/azure-sql/database/policy-reference), version 3.1.0.
It checks for an assessment under the server. One record cannot establish coverage, enabled state, health or currency for every database.
Validate the identifier and [related-resource evaluation](https://learn.microsoft.com/azure/governance/policy/concepts/effect-audit-if-not-exists) before assignment.
Managed Instance, alternative providers and scheduled execution remain outside this pilot.

## Evidence and operations

1. After separate authorisation, confirm Defender coverage and the actual [assessment state](https://learn.microsoft.com/azure/templates/microsoft.sql/2023-08-01/servers/sqlvulnerabilityassessments).
   Match a recent scan to each expected database and verify the alert recipient.
2. Replay a redacted observation with a disabled setting or missing database in an isolated assessment. Confirm the assessor reports drift and the owner receives the finding.
3. Record the revision, inventory, timestamps, control results, ticket and response. Obtain a fresh change decision before repairs. Recheck the setting and scans before closure.

## Control contribution

Assessment supports [NIST CSF 2.0 ID.RA-01](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) and [Microsoft cloud security benchmark v1 PV-2 and PV-5](https://learn.microsoft.com/security/benchmark/azure/mcsb-posture-vulnerability-management).
For [NIST SP 800-53 Rev. 5 CA-7 and RA-5](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf), the owner still needs recurring assessments, validated findings and tracked responses.
