---
type: guardrail
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# GR-007 Security logging and monitoring

Shortening retention or deleting a log destination can destroy evidence. The security owner must review the loss and any preservation obligations before the change.

## Requirement

The service owner must record security events for every in-scope service and prove they reach the approved monitoring destination.
Block production release when required events, delivery evidence or a response owner are missing.

1. Agree the event inventory with the security team. Include privilege changes, denied access, administrative operations and changes to protection settings where available.
2. Record the source, caller, operation, result, time and correlation identifier. Exclude credentials and sensitive payloads.
3. Restrict log readers and deletion rights. Agree retention by event class and table. Monitor ingestion failures and gaps.
4. Route actionable alerts to named responders. If the service lacks a required category, document an alternative source, compensating test, accountable approver and expiry. Stop when that decision expires.

## Pilot and limits

The [Log Analytics standard](../log-analytics.yaml) sets LAW-STD-017. Checkov and Open Policy Agent (OPA) require an explicit workspace default between 30 and 730 whole days on the module's AzAPI workspace.
These bounds come from the [module](../../../infra/terraform/modules/management/log-analytics-workspace/variables.tf). Each adopter must check the exact approved period and workspace plan.
The [Azure Policy candidate](../../../infra/policy-as-code/azure-policy/log-analytics/GR-007-log-analytics-retention.json) audits a missing or out-of-range value. Verify alias support before assignment.

A workspace default does not override [independent table settings](https://learn.microsoft.com/azure/azure-monitor/logs/data-retention-configure).
The checks cannot establish source coverage, delivery, effective table retention or alert operation. Compare the expected workspaces with matched targets before using the [plan results](../../../infra/policy-as-code/LogAnalytics.md).

## Evidence and operations

1. In an authorised test, generate one allowed change and one denied operation for each required source. Correlate both with the destination records within the agreed delay.
2. Check retention and reader permissions for the target tables. Confirm an unauthorised test reader cannot retrieve events.
3. Exercise a missing-event alert in isolation. Record the revision, redacted event references, delay, notification and acknowledgement. Repair gaps and repeat before release.

## Control contribution

The outcome supports [NIST CSF 2.0 PR.PS-04](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) and the Microsoft cloud security benchmark v1 [LT-3, LT-5 and LT-6](https://learn.microsoft.com/security/benchmark/azure/mcsb-logging-threat-detection).
The retention check contributes to [NIST SP 800-53 Rev. 5 AU-11](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf).
AU-2, AU-6, AU-9 and AU-12 need separate evidence of event selection, review, protection and generation.
