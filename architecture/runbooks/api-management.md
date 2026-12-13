---
type: runbook
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-06-13'
---

# API Management operations and recovery

## Scope

Use this for the [internal Developer test gateway](../patterns/integration/apim-standard.md).
All Azure procedures are **NOT RUN**. Never use this profile for production.
The [module](../../infra/terraform/modules/integration/api-management/) controls the service, identity and log destination.
Separate owners manage name resolution, grants, alerts, backup and application programming interface (API) releases.

## Data loss and one-way choices

Creating a service can clear APIs and products. Keep other releases paused during creation and recovery.
Purge permanently ends soft-delete recovery. Never purge for name reuse.
Restoring a backup can overwrite newer configuration. Restore to an isolated test service first.
The service owner approves recovery, the API owner confirms the release and the security owner approves access changes.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| API platform operator | Builds, backs up, restores and monitors the gateway | Return to service with the service owner |
| API and backend owners | Test policies, grants, certificates and business responses | API release and rollback |
| Network owner | Maintains Domain Name System (DNS), subnet and routes | Network changes |
| Security and cost owners | Inspect access, Defender coverage, exceptions and charges | Security decisions and test spend respectively |

## Prerequisites

1. Confirm the service ID, subscription, test environment, subnet and approved release. Stop on any mismatch.
2. Confirm access to read the service, diagnostics, metrics, backend logs and prior policy revisions. Obtain separate authority for changes.
3. Check the operator has an approved private test client, a denied network, synthetic users, a test backend and a safe request.
4. Record acceptable latency, error rates, capacity, backup interval, maximum lost changes and recovery time. Confirm an operator receives a test notification.
5. Check the [standard](../standards/api-management.md), [design decisions](../reference-architectures/integration/azure-api-management-platform.md) and [supporting sources](../patterns/integration/apim-standard.md#sources) before changes.

## Signals

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Gateway name fails or service update stalls | DNS answer, Azure network status, activity log and service health | [Gateway path](#gateway-path) |
| Wrong status or backend refusal | Azure Monitor `Requests` by gateway and backend code, gateway and backend logs | [API access](#api-access) |
| Rising latency or dropped requests | Average `Capacity`, `Duration` and `BackendDuration` | [Load and alerts](#load-and-alerts) |
| Missing service or damaged configuration | Deleted services list, activity log and last completed backup | [Recover the service](#recover-the-service) |

## Gateway path

Use at commissioning and after any network or gateway change.

1. Verify `Developer_1`, test ownership, internal mode, service health and all four approved tags. Reject production use or missing tags (APIM-STD-001, APIM-STD-010, APIM-STD-011).
2. Compare the actual private address with the DNS record for the host in `gateway_url`. Run `Resolve-DnsName $GatewayHost` from the approved client. Correct stale records with the network owner.
3. Run `Test-NetConnection $GatewayHost -Port 443`. Require success privately and no gateway route from the denied network. Block onboarding if either fails (APIM-STD-002).
4. Check the approved subnet rules, management return path, certificate validation, DNS and monitoring dependencies against the [network table](../patterns/integration/apim-standard.md#assumptions-dependencies-and-constraints). Escalate blocked service dependencies.
5. Confirm direct management is disabled, sign-up is off and anonymous visitors require sign-in. These settings alone leave portal availability unresolved (APIM-STD-012).
6. Use the approved service update operation to set `properties.developerPortalStatus` to `Disabled`. Wait for completion. Read back the setting and confirm the unused portal cannot serve content, including after upgrades.

## API access

Use before admitting any API revision or when requests fail.

1. Inspect the effective policy at API and operation scope. Check inherited rules, issuer, audience, expiry and required claims. Refuse broad client keys and subscription-key-only access (APIM-STD-003).
2. Use a valid OAuth 2.0 token, then missing, expired and wrong-audience tokens. Expect the agreed response for the valid request. Expect refusal before the backend for the others.
3. Check the system identity's object ID against the backend grant. Confirm the policy requests the correct backend audience. Verify the backend log attributes the call to that identity (APIM-STD-004).
4. Revoke only a disposable test grant under approval. Expect backend denial while caller authentication still succeeds. Restore the grant and retest. If the backend sees nothing, check its DNS and routes.
5. Check any secret named value and custom certificate references against Key Vault approvals. Use the system identity for a firewalled vault. Stop on missing permissions, clear text or a missing private certificate vault exception (APIM-STD-005).
6. Verify HTTPS on both legs and approved transport encryption. Test an obsolete client and an isolated backend with a mismatched certificate name. Both must fail. Keep name and chain checks enabled (APIM-STD-006).

## Load and alerts

Use when commissioning telemetry or investigating degraded responses.

1. Generate a benign request with a known timestamp. Locate it in the configured gateway log destination. If missing, check `GatewayLogs`, workspace access and ingestion delay.
2. Configure alerts for sustained average capacity and request errors. Test delivery with a temporary test threshold, then restore it (APIM-STD-007).
3. Compare gateway and backend durations over the same interval. Reduce synthetic load and revert a costly policy if only gateway latency rose. Escalate slow dependencies to the backend owner.
4. Enable the approved Defender for APIs plan. Onboard eligible REST APIs in small groups while checking capacity. Pause on degradation and escalate unresolved coverage to security (APIM-STD-008).
5. Reconcile service hours, monitoring and protection charges against the approved budget. Stop further load tests if forecast costs exceed it.

## Back up the service

Use after material changes and at the agreed interval of less than 30 days (APIM-STD-009).

1. Freeze configuration changes. Record the signed-off code, policy revisions and inventory of subscriptions and external dependencies.
2. Verify firewalled Blob storage permits trusted services under dated BLOB-STD-001 and GR-001 approvals. Confirm cross-origin resource sharing is off. Stop if the required path is unavailable.
3. Confirm the service's system identity has Storage Blob Data Contributor on the dedicated backup account. Keep policy editing tightly restricted because the same identity serves backend calls.
4. Run the [documented service backup](../patterns/integration/apim-standard.md#assumptions-dependencies-and-constraints) with `SystemAssignedManagedIdentity`, the approved container and a unique blob name. Poll to completion. Treat an accepted request alone as pending.
5. Verify the blob, time and recorded release. Alert on failure or an overdue backup. Rehearse recovery on the approved schedule before relying on it.

## Recover the service

Use when the service disappears or a release rollback cannot recover the configuration.

1. Pause releases and identify the affected service. Check Deleted Services for its original ID and scheduled purge time. If still recoverable, request owner approval immediately.
2. Recover using the original service ID and the service create-or-update operation with `restore` set to true. Check provisioning status, identity, DNS and configuration against the approved release.
3. If unavailable, select a completed backup less than 30 days old. Prepare an isolated Developer service with its own state and approved backup storage grant. Stop if the restore would overwrite the source.
4. Restore the selected blob with the target system identity. Poll to success. If no usable backup exists, redeploy from code and reconcile any missing subscriptions with their owners.
5. Reapply network configuration, identity grants, diagnostics, certificates, protocols and ciphers from approved sources. Recheck portal status. Reconcile Terraform state with the recovered service before applying any further change.
6. Repeat the gateway, access and alert tests. Compare restored revisions, subscriptions, lost changes and elapsed time with targets. Obtain owner approval before redirecting clients.

## Rollback

1. Stop traffic to a failed revision. Restore the last approved policy, API revision, routes and backend grant. Keep the prior service until validation finishes.
2. Recheck allowed and denied calls, latency and telemetry. Keep access closed and escalate if authorisation or integrity remains uncertain.
3. Retire only the disposable test service after confirming ownership, preserved evidence and no consumers. Remove its DNS records and grants. Confirm no automatic purge and reconcile residual charges.

## Not covered

The platform owner must design production availability and regional recovery separately.
API owners retain consumer data recovery. The security team must investigate any suspected disclosure.

## Evidence to keep

Record times, release references, redacted request outcomes, route checks, alert receipts, recovery comparisons, approvals, costs and cleanup.
Exclude client tokens, subscription keys, raw logs, Terraform state, plan files and full resource IDs.
