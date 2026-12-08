---
type: guardrail
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# GR-003: Mandatory FinOps tags

## Requirement

Tag Azure resources that support tagging with the organisation's approved
minimum cost-allocation metadata at creation. Keep values meaningful,
consistent, and suitable for cost analysis.

## Minimum tag set

These four keys are this repository's example, not a Microsoft requirement.
Change them and the checks together. As written, apply these exact tag keys:

| Key | Requirement |
| --- | --- |
| `cost_centre` | Approved cost-centre or chargeback code; use a documented shared value for centrally funded resources. |
| `owner` | Accountable team or role contact, not a personal secret or credential. |
| `environment` | Approved environment value, such as `production`, `test`, or `development`. |
| `data_classification` | Approved classification value for the resource or its data. |

Use the approved value catalogue and spelling consistently. Do not put
confidential information, credentials, or personal data in tag values.

## Required controls

- Apply the minimum tag set to all taggable resources, including independently
  managed child resources where needed.
- Do not assume a resource inherits tags from a subscription, resource group,
  or parent resource. Confirm the effective tags on the resource being
  reported.
- Where a resource cannot be tagged, record the resource and its cost
  attribution method (for example, an approved parent or allocation mapping).
- Correct missing, invalid, or stale values when ownership or cost allocation
  changes. Exceptions must have an accountable owner and review date.
  Correcting a tag does not fix past cost data, because
  [tags are not applied to historical data](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/understand-cost-mgt-data);
  tag at creation.

## Evidence and operations

Maintain the approved tag-value catalogue and ownership for its upkeep. Check
tag coverage and value quality regularly, and reconcile cost reports against
the allocation rules. Tags support cost analysis but do not by themselves
guarantee that every charge is attributable or allocated as intended.

This is an architecture requirement, not evidence that matching automated
checks or Azure Policy definitions are present. Implementation owners must
align those controls with GR-003.

## Assumptions and limitations

The minimum keys above are a generic baseline; organisations must confirm
their cost model, required values, and any additional metadata. Azure resource
tag support and billing attribution can vary; verify both for the services and
cost records in use.

## Related artefacts and sources

- Capability register: all domains.
- Microsoft Learn: [Use tags to organise your Azure resources and management hierarchy](https://learn.microsoft.com/azure/azure-resource-manager/management/tag-resources).
- Microsoft Learn: [Allocate Azure costs](https://learn.microsoft.com/azure/cost-management-billing/costs/allocate-costs)
  (Enterprise Agreement and Microsoft Customer Agreement only; purchases,
  including reservations and savings plans, are not supported).
- Microsoft Learn: [Understand Cost Management data](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/understand-cost-mgt-data).
