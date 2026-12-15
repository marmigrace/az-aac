---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-03-13'
---

# Restrict one API Management operation to an approved model and application

Guidance, version 0.1, 13 December 2026. API platform owner.
Catalogue `ai-gateway-standard`. Azure plan, policy execution and inference **NOT RUN**.

## Use this pattern?

The [module](../../../infra/terraform/modules/ai/ai-gateway/) installs one API policy
on an existing internal Azure API Management service. It admits one Microsoft Entra application,
limits calls and sends chat completions to one Azure OpenAI deployment using the gateway identity.
It creates no gateway, API, operation, model, grants or diagnostics.

**Removing the policy can expose an existing operation under inherited rules alone.**
Keep the test API unreachable to consumers until the effective policy passes review.
Use the [integration guide](../../tech-select-guide/technology-selection-guide-integration.md)
and [gateway design](../../reference-architectures/ai/azure-ai-gateway-platform.md) to assess fit.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| The API has an existing policy, live users or multiple operations | The policy affects every operation and can change live routing | Isolate a test API with one POST operation and no API-level policy. |
| A consumer needs delegated users, several models or hard spend enforcement | This profile counts calls for one application and routes to one deployment | Design separate authorisation, metering and budget controls. |

Price incremental gateway capacity, provider tokens, transfer, monitoring and custom metrics.
Stop if the service owner cannot isolate the route, prevent direct provider access or fund the test calls.

### What you supply

Use the [AI gateway example](../../../infra/terraform/examples/ai-gateway/).

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `api_management_id`, `api_name` | Matching subscription, existing internal classic Premium service or Developer lab, and isolated API identifier | Gateway owner |
| `tenant_id`, `audience`, `client_id` | Tenant, API application audience and permitted client identifiers | Identity owner |
| `backend_host`, `deployment_name`, `api_version` | Owner-verified Azure OpenAI hostname, approved deployment and supported stable date in `YYYY-MM-DD` form | Model owner |
| `calls_per_minute`, `calls_per_day` | Positive whole request limits. Daily quota must cover at least one minute's allowance. | Consumption owner |
| Deployer identity | Read applicable policies and manage only the dedicated API policy | Access owner |
| State backend | Separate protected `azurerm` key for this API policy. Keep the parent service in its own state. | State owner |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Override a policy or change its parent | Authentication, routing or redaction can change for every request | Save the effective policy and API configuration. Reject an existing API-level policy or conflicting operation rules. |
| Change destination or model | Requests may disclose data or produce incompatible answers | Verify endpoint ownership, processing geography and the model contract. Keep a tested prior mapping. |
| Change the [API, service or group](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/api_management_api_policy) | Terraform replaces the policy. The old operation can lose protection. | Block access to both scopes before the change. |
| Change the client or API identifier | Counters and historical cost attribution can separate | Record the change time, reconcile usage across both identities and recheck the approved budget. |

## Logical diagram

The view separates caller authentication from the gateway's authority to invoke a model.
[Editable drawing](../../diagrams/ai-gateway-standard-logical.drawio), guidance 0.1, API platform owner.

![One application reaches an API policy in the existing gateway. A managed identity invokes a fixed private model endpoint.](../../diagrams/ai-gateway-standard-logical.drawio.svg)

The new policy runs inside the existing service. The provider owner must block direct caller access independently.

## Assumptions, dependencies and constraints

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| [API Management standard](../../standards/api-management.md) | Gateway owner | Verify tier, internal placement, approved protocols, certificate checks, backups, locks, tags, capacity, security monitoring and an isolated test operation. |
| [Private connectivity](../../standards/private-connectivity.md) and [model controls](../../standards/microsoft-foundry.md) | Network and provider owners | Confirm private name resolution, approved egress, provider key access off, no direct consumer grant and no unauthorised alternate path. |
| [Identity](../../standards/managed-identity.md) | Identity team | Configure the resource application to issue `idtyp=app`. Grant `AI.Invoke` to one client. Enable the gateway's system-assigned identity. Restrict its model rights to inference. |
| [Telemetry](https://learn.microsoft.com/en-us/azure/api-management/emit-metric-policy) | Monitoring owner | Enable Application Insights integration, API logging and custom dimensions. Exclude bodies, credentials and sensitive headers from every capture path. |

### Well-Architected trade-offs

| Pillar | Decision and evidence |
| --- | --- |
| Reliability | Fail on provider outage. Verify no alternate model, region or uncontrolled retry. |
| Security | Validate the caller and constrain the backend independently. A trusted hostname suffix alone cannot establish ownership. |
| Cost Optimization | Compare request counters with billed tokens. A large response costs more than a small one at the same call count. |
| Operational Excellence | Store policy and routing together. Recalculate effective policy after any parent change. |
| Performance Efficiency | Measure gateway overhead, provider latency and burst behaviour under concurrent requests. |

## Build it

From the example directory, set `LAB_DIR` to a protected directory outside this repository.
Keep a separate directory for each service's settings and saved plan.
These steps are untested in Azure. Use an authorised lab with no existing consumers.

1. Verify one HTTPS-only POST operation reachable only by approved testers. Confirm operation-level `<base />` inheritance in each section where policies exist. Inspect [inheritance](https://learn.microsoft.com/en-us/azure/api-management/api-management-howto-policies) at global, product, API and operation scopes. Require normal backend forwarding with no override, redirect, leakage or bypass.
2. Reject an inherited [backend identifier](https://learn.microsoft.com/en-us/azure/api-management/set-backend-service-policy) that prevents the child `base-url` override. Confirm only the approved destination can receive the [managed identity token](https://learn.microsoft.com/en-us/azure/api-management/authentication-managed-identity-policy).
3. Run `terraform init -backend-config="$LAB_DIR/lab.hcl"` using the state owner's settings. Check the isolated key, subscription and exact API.
4. Run `terraform plan -var-file="$LAB_DIR/lab.tfvars" -out="$LAB_DIR/lab.plan"` and `terraform show "$LAB_DIR/lab.plan"`. Require only one API policy creation. Reject parent changes, existing policy replacement or secret values.
5. Apply the approved file with `terraform apply "$LAB_DIR/lab.plan"`. Compare the deployed XML with the reviewed template and inspect the combined policy on the operation.
6. Send a synthetic authorised request. Verify the selected deployment, fixed version and backend identity. Reject a missing token, wrong tenant, audience, [client](https://learn.microsoft.com/en-us/azure/api-management/validate-azure-ad-token-policy), user token or absent role.
7. Test a substituted path, query override, supplied key, `x-policy-id`, debug headers and direct provider call. Require no route or filter bypass. Search all logs for synthetic markers.
8. Exercise the [minute rate](https://learn.microsoft.com/en-us/azure/api-management/rate-limit-by-key-policy) and [daily quota](https://learn.microsoft.com/en-us/azure/api-management/quota-by-key-policy) separately. Expect 429 and 403 respectively. Stop at the approved test budget.

## Requirement inheritance

The [AI gateway standard](../../standards/ai-gateway.md) supplements the base service standard.
Read each inherited control alongside its external dependencies.

| ID | Disposition | Delivery or check |
| --- | --- | --- |
| AIG-STD-001 | Inherited | Test the approved gateway path and refusal from direct consumers, alternate endpoints and deployment-free model routes. |
| AIG-STD-002 | Inherited | Check token issuer, audience, explicit application, app-only identity and role with positive and negative requests. |
| AIG-STD-003 | Inherited | Verify the system identity's provider role and prove the gateway fails closed when it cannot acquire a token. |
| AIG-STD-004 | Inherited | Verify encryption on both legs and restricted telemetry access. Inspect normal and error paths for leaked credentials, prompts and responses. |
| AIG-STD-005 | Inherited | Bind the reviewed host, deployment and version. Simulate timeout and outage. Confirm no fallback. |
| AIG-STD-006 | Inherited | Preserve policy, mapping and inherited baseline. Rehearse restoration on the isolated API. |
| AIG-STD-007 | Inherited | Map `AdmittedRequests` by API ID to the sole client. Correlate latency, denials and upstream errors separately. |
| AIG-STD-008 | Inherited | Try altered paths, claims, counter spoofing and credentials. Verify the effective backend receives only approved traffic. |
| AIG-STD-009 | Inherited | Verify each policy on the selected classic tier. Reserve Developer for a lab. |
| AIG-STD-010 | Inherited | Replay approved synthetic inference, safety and failure fixtures before policy or model promotion. |
| AIG-STD-011 | Inherited | Test rate and quota counters for the same client and API over 60 and 86,400 seconds. Measure retries, concurrent calls and streaming behaviour. |
| AIG-STD-012 | Inherited | Reconcile allowed requests with provider usage and invoices, recording retries and the accountable consumer. |

## Run it

Gateway operations owns the policy. The model owner controls provider grants and destinations.
Use the [gateway runbook](../../runbooks/ai-gateway.md). Recovery remains untested.

| Alert | Signal | Response |
| --- | --- | --- |
| Caller failures | Authentication, rate, quota and provider status | Identify which stage refused the call before granting access or raising limits. |
| Unexpected billing | Provider usage without matching gateway traffic | Suspend access. Investigate direct credentials, alternate endpoints and retry behaviour. |

| Change | How to do it safely |
| --- | --- |
| Roll back a revision | Isolate the API, reinstate the reviewed policy and mapping, then retest caller denial and backend selection. |
| Remove the first policy | Block invocation before removal. Prove the API remains unreachable and leave the shared service intact. |

## Gaps and limits

The policy counts requests. Token metering stays with the provider. Distributed rate limits are approximate.
Header deletion cannot redact earlier logs, parent policies or request bodies. The base team must test effective diagnostics.
The [guardrail register](../../standards/all-resources/coverage.yaml) gives no policy-specific Checkov, OPA or Azure Policy proof for GR-001 or GR-002.
Apply the [nine AI workload guardrails](../../standards/all-resources/ai-profile.md) alongside the platform guardrails.
Verify GR-003 on the parent and map this policy's costs to its API.

## Sources

[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) informs the private paths.
[Evidence and open checks](../../../sources/claims/gateway-standard.yaml) identify policy constraints.
