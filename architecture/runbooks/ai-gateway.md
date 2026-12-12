---
type: runbook
maturity: guidance
sources_checked: null
review_by: '2027-03-13'
---

# API Management AI policy operations and recovery

## Scope

This policy controls a single existing chat operation. It creates no gateway. The base service owner retains the API, network, identity and diagnostics.
Use the [pattern](../patterns/ai/gateway-standard.md) and [standard](../standards/ai-gateway.md).
All Azure procedures are untested. Use synthetic data in an isolated test boundary only.

## Data loss and one-way choices

Removing or replacing the policy may expose the operation under inherited rules. The API owner must deny access independently before attachment, change or removal.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| API operator | Runs the change and watches service health | Recovery steps and return to service |
| Gateway, identity and model owners | Check dependencies and test service behaviour | Impact, test window and rollback conditions |
| Cost owner | Prices the full test window and checks actual charges | Spend limit and stop time |

## Prerequisites

Verify an isolated API with exactly one POST operation, no existing API policy and no active consumers. Check inherited locks. Never remove a shared lock.
Confirm internal classic Premium or Developer for the lab only. Verify policy availability, Defender coverage or a valid exception and safe diagnostic settings (AIG-STD-009).
Store the reviewed XML, effective policy and mapping securely. Reject a parent backend identifier, overrides, unauthorised redirects, retries or alternate operations (AIG-STD-006).
Agree the maximum disruption, data loss, alert destination and named stop authority.
Stop on an unexpected resource, public route, confidential payload or unpriced dependency.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Missing or incorrect denial | Gateway status, effective policy and backend hit count | Verify identity and routing |
| Spike in errors or throttles | Gateway and backend status, latency and counters | Check usage and failures |
| Sensitive marker appears | Restricted diagnostic search | Check usage and failures |

## Verify identity and routing

If an unexpected caller succeeds, deny all access outside the API immediately and escalate. Preserve the effective policy.
Keep the API blocked to other callers. Use synthetic requests only after the owner approves isolation and funds the test.

1. Check each section inherits first at API and operation scopes. Verify HTTPS-only access and the gateway system identity. Verify the sole route, pinned date, deployment, trusted host ownership, TLS validation and denied direct access to the model (AIG-STD-001, AIG-STD-005).
2. Acquire an app-only token for the permitted client. Verify tenant, audience, mandatory `idtyp=app` claim and application role `AI.Invoke`. Test wrong values, delegated and absent tokens. Expect rejection before backend contact (AIG-STD-002).
3. Confirm the gateway uses its own scoped managed identity. Test denied backend authorisation on the isolated route. Require failure without a credential fallback (AIG-STD-003).
4. Send a synthetic request and repeat with altered path, query, policy header and caller key. Verify only the approved mapping is used. Reject alternate model selection (AIG-STD-008, AIG-STD-010).

## Check usage and failures

Block traffic immediately on suspected leakage or wrong routing. Preserve restricted evidence and alert security operations.
Use these tests only after containment in the funded, isolated lab.

1. Test rate and daily limits separately with small approved counts. Expect 429 for rate and 403 for quota. Compare concurrent, retry and streaming behaviour only within budget (AIG-STD-011).
2. Correlate admitted calls by API ID with the sole consumer, latency, gateway errors and provider charges. Confirm alert receipt. Treat calls and billed tokens separately (AIG-STD-007, AIG-STD-012).
3. Search all authorised log destinations for synthetic request and response markers. Check successful and failed requests. Forbid trace grants, header secrets and body capture (AIG-STD-004).
4. Simulate an upstream failure only with an isolated test dependency. Verify no substitution.

## Rollback

1. Deny the operation externally. Restore the prior approved policy and mapping, compare effective policy, then rerun identity, denial, quota and telemetry checks.
2. For initial installation with no prior policy, keep access denied during removal. Confirm only the lab policy disappears. Return control to the API owner.

## Not covered

The model owner must separately enforce tool, storage and content constraints. The policy does not inspect request bodies or cap token spend.

## Evidence to keep

Keep the XML digest, counters, response classes, backend choice, marker search outcome and restoration check in a restricted evidence store.
Record UTC start and finish, expected and observed outcomes, alert receipt, cleanup and final costs.
Remove identifiers, user data, credentials, plans and state from the review copy.
