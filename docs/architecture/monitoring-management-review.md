# Batch 23 monitoring and configuration assurance checkpoint

12 December 2026. Starting revision: `e03c760809b6199dc4c36a546f15817a6ab2d46c`. Tracks [issue 182](https://github.com/marmigrace/az-aac/issues/182).

| ID | Severity | Finding and fix | Remaining verification |
| --- | --- | --- | --- |
| LAW-01 | High | Missing workspace architecture; created with standard, pattern, module, controls, runbook and component evidence. Registered in coverage. | Integrated collection, recovery and alert delivery. |
| MON-01 | High | Reconciled stale Monitor, pattern and runbook statements with the 11 December workspace test. | Workload and policy enforcement. |
| LAW-02 | High | Private endpoint does not govern diagnostic delivery or every ingestion/query feature. Clarified path design. | DNS, allowed and denied paths and supported clients. |
| LAW-03 | High | Shared access conditions do not alone prove isolation. Recorded Microsoft wording conflict, inherited permissions and export risks. | Both query contexts, positive and negative tests. |
| LAW-04 | High | Daily cap, retention reduction and deletion affect availability and recovery. | Silence/cap alerts, restore and regional rehearsal. |
| AUT-01 | High | Runbook scoping alone does not restrict execution. Separate trust boundaries and replace incompatible triggers. | Denied jobs, webhook revocation and cutover. |
| DASH-01 | Medium | Dashboard and tile-data permissions differ; empty tiles are not proof of health. | Persona and data-access tests. |
| APP-01 | High | Archived snapshots expire; protect rollback snapshots. Strict KVSet imports can delete unrelated data. | Restart, rollback, deletion preview and import rehearsal. |

## Source evidence

Sampled primary-source review on 12 December 2026. The workspace facts file
contains short exact anchors for its linked Learn pages. Other anchors:

- [Automation RBAC](https://learn.microsoft.com/en-us/azure/automation/automation-role-based-access-control): "create and manage jobs for all runbooks in the account."
- [Disable local authentication](https://learn.microsoft.com/en-us/azure/automation/disable-local-authentication): "Start a runbook job using Azure Resource Manager template".
- [Automation webhooks](https://learn.microsoft.com/en-us/azure/automation/automation-webhooks): "invoke the runbook with no further authentication."
- [Dashboard access](https://learn.microsoft.com/en-us/azure/azure-portal/azure-portal-dashboard-share-access): "individual tiles within a dashboard can enforce their own access control requirements".
- [App Configuration snapshots](https://learn.microsoft.com/azure/azure-app-configuration/concept-snapshots): "it automatically disappears from the system when the expiration time passes".
- [Import and export](https://learn.microsoft.com/azure/azure-app-configuration/howto-import-export-data): "any key-values in the store that are not included in the configuration file are deleted".

## Validation boundary

The Monitor and workspace logical views have editable Mermaid sources and
matching inline views. The central monitoring pattern is aligned. Existing
Automation, dashboards and App Configuration diagrams remain subject to
independent review. No native Draw.io export or visual inspection is claimed.
Coverage is updated to 74/74 registered resources with reference architectures,
not 74 assured architectures. Affected generated views use the existing
generator's calculations and formatting; full generator validation remains open.

The workspace Azure test is dated 11 December, not this review. No new Azure
tests or resources. Local checkout failed: Could not resolve host github.com.
Full local checks NOT RUN. Existing CI is required. No source approval,
complete claim verification, independent acceptance, Terraform behaviour,
policy, workflow, billing or settings changes are claimed.
