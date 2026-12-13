---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-03-13'
---

# Create a private Microsoft Foundry account and project before enabling inference

Guidance, version 0.1, 13 December 2026. AI platform owner.
Catalogue `ai-foundry-standard`. Azure plan, deployment and model tests **NOT RUN**.

## Use this pattern?

The [module](../../../infra/terraform/modules/ai/microsoft-foundry/) creates a
`Microsoft.CognitiveServices/accounts` resource of kind `AIServices` on S0 and
[one child project](https://learn.microsoft.com/en-us/azure/foundry/how-to/create-resource-template).
Both receive system-assigned identities. The account denies public access, network bypass and local authentication.
Choose this boundary for a consumer that can operate one account, one project and a private client path.

**Deleting a project can lose its state. Purging the account rules out recovery.**
The example creates no model by default. This alone cannot prevent charges from
[instant model access](https://learn.microsoft.com/en-us/azure/foundry/concepts/instant-models).
Keep data-plane access closed until the owner verifies the restrictions.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| Prompts must stay in one region | The opt-in [Standard deployment](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types) permits processing within the Azure geography | Stop until the data owner accepts a verified processing boundary. |
| Agents, tools or a legacy hub project are needed | Those paths require separate state, identity and egress decisions | Reassess the [Foundry design](../../reference-architectures/ai/microsoft-foundry-platform.md) using the [selection guide](../../tech-select-guide/technology-selection-guide-start-here.md). |

Price private endpoints, name resolution, logs, evaluation and any input and output tokens.
Stop without a budget owner, approved data handling, supported region and a means to close inference.

### What you supply

Use the [Foundry example](../../../infra/terraform/examples/microsoft-foundry/).

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `location`, `name`, `tags` | Dedicated scope, supported location, unique [custom subdomain](https://learn.microsoft.com/en-us/azure/foundry/concepts/authentication-authorization-foundry) and allocation tags | Platform owner |
| `project_name` | A project within this account's trust boundary | Consumer |
| `model` | Leave null. A separate approval can supply `deployment_name`, OpenAI `name`, `version`, whole `capacity` units and `rai_policy_name` | Model and safety owners |
| Deployer identity | Manage the account and project. Grant deployment authority separately. Restrict purge, key listing and role grants. | Access owner |
| State backend | Protected `azurerm` container and unique key for this account and project | State owner |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Change account name, group, location or established [subdomain](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cognitive_account) | Client paths, identities and role bindings can break | Capture endpoints, roles and dependencies. Stage a new account for changes that force replacement. |
| Change [project](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cognitive_account_project) name, account or region | Terraform replaces the project. Disabling project management on this account also forces replacement. | Preserve external state and test migration first. |
| Remove project or account | Project data can disappear. [Account recovery](https://learn.microsoft.com/en-us/azure/ai-services/recover-purge-resources) requires eligibility within 48 hours. | Retain external definitions and state. Keep provider purge on destroy disabled. Never rely on account recovery for child state. |
| Rename or repoint the [deployment](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/cognitive_deployment) | A new account, model name or tier can replace it and interrupt inference. | Prove a parallel path separately. This example manages at most one deployment. |
| Pin a model version | [Retirement](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirements) stops the deployment under `NoAutoUpgrade` | Agree a migration date and validate a replacement before the support window closes. |

## Logical diagram

Platform operators can see which resources exist before anyone can submit a prompt.
[Editable drawing](../../diagrams/ai-foundry-standard-logical.drawio), guidance 0.1, AI platform owner.

![The account contains a project and an optional deployment. Private connectivity, roles and callers are external.](../../diagrams/ai-foundry-standard-logical.drawio.svg)

The optional deployment belongs to the account alongside the project.
Do not rely on a project assignment to isolate account-wide network access or model permissions.

## Assumptions, dependencies and constraints

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| [Private endpoint](https://learn.microsoft.com/en-us/azure/foundry/how-to/configure-private-link) and [private connectivity](../../standards/private-connectivity.md) | Network team | Match account endpoint approval and private DNS answers for each service hostname. Test public denial. |
| [Managed identity](../../standards/managed-identity.md) and role review | Identity team | Check inherited account grants and project grants separately. Prove callers cannot list keys or reach unrelated projects. |
| Model eligibility and safety | AI service and data owners | Confirm current region, version, Standard support, available quota, capacity increments, approved filter, retention and processing geography. |

### Well-Architected trade-offs

| Pillar | Decision and evidence |
| --- | --- |
| Reliability | Use one explicit model route. Test quota exhaustion and controlled errors without silent fallback. |
| Security | Deny public and key access. Verify effective grants, filters and permitted processing before inference. |
| Cost Optimization | Separate setup from metered calls. Reconcile model usage with the named consumer's budget. |
| Operational Excellence | Pin the model and safety policy. Track retirement and rehearse a replacement. |
| Performance Efficiency | Load test the approved token mix. Measure latency, throughput and throttling before increasing capacity. |

## Build it

From the example directory, set `LAB_DIR` to a protected directory outside this repository.
Keep a separate directory for each service's settings and saved plan.
These steps are untested in Azure. Use only an authorised lab and synthetic inputs.

1. Verify account placement, role inheritance and controls on deployment-free inference. Stop if the owner cannot rule out unapproved usage.
2. Run `terraform init -backend-config="$LAB_DIR/lab.hcl"` in the example using private settings. Check the intended key and confirm purge on destroy remains off.
3. Run `terraform plan -var-file="$LAB_DIR/lab.tfvars" -out="$LAB_DIR/lab.plan"` and `terraform show "$LAB_DIR/lab.plan"`. Expect the account and project only. Reject deployments, public access, bypass, keys or replacements.
4. Apply the approved file with `terraform apply "$LAB_DIR/lab.plan"`. Verify account and project IDs and an empty deployment inventory.
5. Have the network owner establish private access. Verify public and unauthorised denial without invoking models. Check rules for instant model names and `Auto` separately. End the model-free test here.
6. For a separately funded model trial, set `model` in the private input file. Save a new plan with `terraform plan -var-file="$LAB_DIR/lab.tfvars" -out="$LAB_DIR/model.plan"`. Review it with `terraform show "$LAB_DIR/model.plan"`. Require one added deployment and no other changes.
7. Obtain approval for that exact plan and apply it with `terraform apply "$LAB_DIR/model.plan"`. Check the deployed model name, version, `Standard` capacity, `NoAutoUpgrade` and safety policy against the approval. Stop on any difference.
8. Verify denial of instant models and `Auto` only in a funded inference test. Test private managed identity access with synthetic input. Reject other identities and prohibited content.

## Requirement inheritance

The [Foundry standard](../../standards/microsoft-foundry.md) applies.
Model duties become operational when the model owner enables inference.

| ID | Disposition | Delivery or check |
| --- | --- | --- |
| FND-STD-001 | Inherited | Inspect public access off, default deny and no bypass. Test private dependencies and a refused public call. |
| FND-STD-002 | Not applicable | No agents or tools. Reopen egress controls and denied-destination tests before introducing either. |
| FND-STD-003 | Inherited | Scope each grant to the narrowest supported project or deployment. Test cross-project denial. |
| FND-STD-004 | Inherited | Validate system identities, dependency grants and keyless token requests. Reject key authentication. |
| FND-STD-005 | Inherited | Record data classification, geography, retention and encryption for prompts, responses, persisted state and diagnostics. |
| FND-STD-006 | Inherited | Validate quota and load targets. On saturation, return a bounded failure and avoid alternate providers. |
| FND-STD-007 | Inherited | Keep versioned model, filter and access definitions outside Foundry. Rehearse rebuilding and reattaching dependencies. |
| FND-STD-008 | Inherited | Check inference failures, latency, usage and safety actions. Trigger an alert and verify prompt and response content is absent. |
| FND-STD-009 | Inherited | Challenge injection, data disclosure, tool requests and [filter overrides](https://learn.microsoft.com/en-us/azure/foundry/guardrails/how-to-create-guardrails) using synthetic fixtures. Reject unapproved `x-policy-id` changes. |
| FND-STD-010 | Inherited | Record version, type, support end and an evaluated replacement for every enabled deployment. |
| FND-STD-011 | Inherited | Require signed evaluation and rollback decisions for any model or safety change. Treat tools as a new design. |
| FND-STD-012 | Inherited | Map usage, allocated quota and cost alerts to the consumer. Explain differences from billed usage. |

## Run it

The AI platform team owns the account. The model owner coordinates consumer cutover.
Follow the [Foundry runbook](../../runbooks/microsoft-foundry.md). Recovery remains untested.

| Alert | Signal | Response |
| --- | --- | --- |
| Unexpected inference | Provider usage with no approved caller | Suspend grants. Check inherited permissions, instant access, router and endpoint paths. |
| Capacity or retirement failure | Throttling or unavailable model | Bound retries. Check quota and lifecycle before changing model or geography. |

| Change | How to do it safely |
| --- | --- |
| Replace a model | Test a separately approved deployment side by side. Revert traffic only while the old version remains supported. |
| Retire the test | Withdraw access and confirm no callers remain. Retain required records. Have the network owner detach dedicated connections before account removal. Avoid purge. |

## Gaps and limits

No safety policy, endpoint, grant, monitoring or instant-access restriction is provisioned here.
The [guardrail register](../../standards/all-resources/coverage.yaml) records partial GR-001 and GR-004 coverage.
The GR-001 [Checkov check](../../../infra/policy-as-code/checkov/microsoft-foundry/checks/GR_001_foundry_network.py),
[OPA rule](../../../infra/policy-as-code/opa/microsoft-foundry/GR_001.rego),
[tests](../../../infra/policy-as-code/opa/microsoft-foundry/GR_001_test.rego) and
[Azure Policy candidate](../../../infra/policy-as-code/azure-policy/microsoft-foundry/GR-001-microsoft-foundry-public-access.json)
address only the public network flag on the account.
The GR-004 [Checkov check](../../../infra/policy-as-code/checkov/microsoft-foundry/checks/GR_004_microsoft_foundry_local_auth.py),
[OPA rule](../../../infra/policy-as-code/opa/microsoft-foundry/GR_004.rego) and
[Azure Policy candidate](../../../infra/policy-as-code/azure-policy/microsoft-foundry/GR-004-microsoft-foundry-local-auth.json)
address only `disableLocalAuth` on the `AIServices` account. Confirm Azure aliases and assignment separately.
Apply the [nine AI workload guardrails](../../standards/all-resources/ai-profile.md) and the offline [Foundry scope check](../../../scripts/check_ai_deployment.py) alongside the platform guardrails.
Private resolution, bypass and connectivity need live tests. GR-002 encryption and GR-003 cost allocation lack service-specific policy checks.

## Sources

[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) informs network placement.
[Evidence and open checks](../../../sources/claims/foundry-standard.yaml) identify model and account constraints.
