# Set 2: Governance and FinOps assurance (Batch 26)

Targeted review dated 12 December 2026. Starting main: `aa3e6660aef1e705c32ad95d454032c52a06ce33`.
Tracks [issue 186](https://github.com/marmigrace/az-aac/issues/186).

This is a targeted review in one assistant session using governance, security,
policy engineering, FinOps, evidence and diagram workstreams. It is not
independent agent acceptance or full product claim coverage.

## Findings and corrections

| ID | Severity | Finding | Primary evidence (opened 12 December 2026) | Correction and acceptance test |
| --- | --- | --- | --- | --- |
| POL-01 | High | Compliance evaluation and enforcement are different. Enrolment is a preview feature. | [Assignment structure](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/assignment-structure) and [enrolment](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/enrollment-structure): "the policy effect isn't enforced." | Document Enroll preview and production default. Verify enrolled and unenrolled behaviour before any exception. Keep observation and remediation authority separate. |
| POL-02 | High | Delete denial has cascade and subscription limits. | [denyAction](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/effect-deny-action): "Policy doesn't block removal of resources that happens during a subscription deletion." | Test direct, parent and group deletion in a disposable scope. Use separate recovery controls. |
| POL-03 | High | Modify can skip a change or conflict based on request API version and alias. | [Modify](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/effect-modify): "the policy evaluation falls back to the specified conflictEffect." | Test real request shapes, conflicting rules, expected resulting state and remediation. |
| POL-04 | High | Policy evaluation and resource remediation use different identities. | [Remediation](https://learn.microsoft.com/en-us/azure/governance/policy/how-to/remediate-resources): "Policy evaluation uses the identity of the caller that initiated the API request." | Test actual caller and scoped remediation principal. No authority inferred from compliance. |
| POL-05 | High | Exemptions can conceal gaps in compliance totals and extend outside the assignment scope. | [Exemption structure](https://learn.microsoft.com/en-us/azure/governance/policy/concepts/exemption-structure): "Resources that are exempt count toward overall compliance". | Report exemptions separately. Require narrow selectors, expiry and move-specific approval. |
| COST-01 | Medium | Budget forecasts and actual alerts are not hard spend limits. | [Budgets](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-acm-create-budgets): "Resources aren't affected, and your consumption isn't stopped." | Separate alerting from approved protective controls. Test notification and response without automatic destructive action. |
| COST-02 | High | Allocation rule ordering can leave a later rule without any source cost. | [Allocate costs](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/allocate-costs): "Rules are processed in the order in which they get created". | Version the order, test overlapping rules and reconcile source/allocated totals and unallocated amounts. |
| COST-03 | High | Incomplete exports or multiple month-to-date runs can distort reports. | [Exports](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/tutorial-improved-exports): "you must ingest each partition of the export." | Validate manifests, scope, period and partition counts. Reject incomplete runs and preserve original snapshots. |
| COST-04 | Medium | Cost tags can restate open-month allocation without tagging resources. | [Tag inheritance](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/enable-tag-inheritance): "Any update to the setting or the tags being inherited takes effect for the current month." | Preserve the mapping and evidence for each period and separate tag compliance from reporting. |
| MG-01 | High | Subscription moves can change effective grants and inherited controls, including mover access. | [Manage management groups](https://learn.microsoft.com/en-us/azure/governance/management-groups/manage): "You can move the subscription only to another management group where you have the Owner role." This applies to inherited Owner. | Compare both parents and effective permissions, pre-approve destination exceptions and test actual access and policy after placement. |
| MG-02 | High | A directory transfer does not revoke all old credentials and requires rebuilding data-plane access. | [Transfer subscription](https://learn.microsoft.com/en-us/azure/role-based-access-control/transfer-subscription): "Until the credentials are updated, users will continue to have access after the transfer." | Inventory and rotate legacy credentials under approval. Restore appropriate vault access model and verify target and former principal behaviour. |

## Validation and implementation boundary

- Three architecture documents updated. Two missing policy and cost logical
  views and their deployment views added. Existing management group logical
  view updated in place and a separate move-focused deployment view added.
  Six source and inline Mermaid pairs checked. These are editable conceptual
  diagrams, not native Draw.io publication or visual approval.
- Existing plain-writing baseline checked for the three modified reference
  architectures before commit. No validator or baseline change.
- Existing management group facts extended with source anchors. Policy and
  Cost Management findings are anchored above. Full claim files for those
  designs and complete source validation remain outstanding. New registry
  entries are candidates, not source approvals.
- No Azure operations, Terraform or policy implementation changes, financial
  changes, workflow, settings or billing changes. No independent review or
  production readiness is claimed. Full repository CI and actual rendered
  drawing review remain open.
- PR #185 passed all five checks and is now merged. This set was reconciled
  with main at `054ae9fc5285fb4f4752ee7c687537e1e9751b04`, preserving the merged source registry.
  Its own CI and owner review remain required. Only the owner merges.
