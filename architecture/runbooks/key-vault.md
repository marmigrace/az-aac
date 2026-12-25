---
type: runbook
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Key Vault operations and recovery runbook

Maturity: guidance. Rehearse these procedures outside production.

The [11 December 2026 deployment](../../infra/tests/azure/key-vault/evidence-2026-12-11.md)
verified the vault settings, an approved private endpoint connection, delete
lock enforcement and correction of firewall bypass drift. The
[diagnostics run](../../infra/tests/azure/key-vault/evidence-2026-12-11-diagnostics.md)
found 14 `AZKVAuditLogs` rows for the test vault. It used the subscription
owner's access. One certificate rotation was
[rehearsed](../../infra/tests/azure/key-vault/evidence-2026-12-25-rotation.md) on 25 December 2026 in a throwaway vault.
Private client DNS, consumer permissions, alert delivery, secret and key
rotation, and recovery still need separate tests.

## Scope

Access reviews and loss, throttling, expiry and rotation, deletion recovery and
rehearsal, backup, regional failure, compromise and tool versions, for a vault
designed from the
[private Key Vault pattern](../patterns/security/private-key-vault.md).

The [Terraform module](../../infra/terraform/modules/security/key-vault/main.tf)
manages the vault, its private endpoint and DNS zone group, and optionally
diagnostic settings and a delete lock. It does not manage secrets, keys,
certificates, role assignments, alerts, Defender or Event Grid subscriptions. A
change made in the portal or CLI can differ from state. Plan before the next
apply, and stop if the plan replaces or destroys the vault.

## Data loss and one-way choices

- **Purge protection cannot be turned off** once on. A deleted vault keeps its
  name until retention ends.
- **Soft-delete retention cannot be changed** after the vault is created.
- **Purge is permanent.** Where purge protection is off, the approver must agree
  before anyone purges.
- **A backup copy cannot be revoked.**
- Replacing the vault leaves the new one empty (inferred, untested). The approver
  must agree to any removal.
- Moving the subscription to another tenant permanently deletes role assignments.
  See [access denied](#access-denied-401-or-403).
- Rotation that revokes an old credential too early causes an outage. A key that
  is disabled or deleted can stop the services that depend on it.

The sources are in the
[pattern](../patterns/security/private-key-vault.md#decide-before-you-create-it).

## Roles

Generic roles. No person or team is assigned.

| Role | Does | Approves |
| --- | --- | --- |
| Platform operator | Vault configuration, alerts, recovery and rehearsals | Nothing |
| Item owner | Secrets, keys and certificates, rotation and expiry | Item changes |
| Application owner | Caching, retries, repointing and validation | Consumer changes |
| Network owner | Private endpoint, DNS and client paths | Network changes |
| Identity and security owner | Role assignments, reviews, incidents and exceptions | Exceptions |
| Monitoring owner | Diagnostic setting, alerts and responders | Alert changes |
| Approver | Adopter input | Recovery, purge, removal, key replacement and failover |

## Prerequisites

- Inputs the adopting organisation supplies: recovery targets, alert thresholds,
  review and rehearsal cadence, approvers, escalation path and communication
  channel.
- A vault record: application, region, environment, tenant, tier, retention,
  purge protection, consumers and item owners.
- A diagnostic setting to a Log Analytics workspace.
  [Logging is not on by default](https://learn.microsoft.com/en-us/security/benchmark/azure/baselines/key-vault-security-baseline).
  Confirm a recent `AuditEvent` for this vault in `AZKVAuditLogs` (KV-STD-011).
  In the Terraform example, set `log_analytics_workspace_id` and leave
  `diagnostic_settings` empty. This sends audit events to the dedicated table.
  For an existing `AzureDiagnostics` configuration, record the agreed migration
  decision and query the table that receives the logs.
- Recovery rights agreed in advance. Rights for soft-deleted vaults are needed
  [at subscription level](https://learn.microsoft.com/en-us/azure/key-vault/general/key-vault-recovery).
- A network path to the private endpoint for data operations.
- Management tools on [supported versions](#check-management-tool-versions).

Never put secret values in tickets, logs, evidence or this repository.

## Signals

The monitoring owner creates the alerts in
[step 6 of the pattern](../patterns/security/private-key-vault.md#build-it).
Test access failures and deletions, then confirm the named responder receives
both notifications (KV-STD-006, KV-REQ-013). Metric names come from the
[monitoring reference](https://learn.microsoft.com/en-us/azure/key-vault/general/monitor-key-vault-reference),
and conditions from Microsoft's
[recommended alerts](https://learn.microsoft.com/en-us/azure/key-vault/general/alert).
Confirm or replace each threshold for your workload.

| Symptom | Signal | Go to |
| --- | --- | --- |
| Vault unavailable | `Availability` below 100% | [Zone or regional failure](#zone-or-regional-failure) |
| Slow calls | `ServiceApiLatency` average above 1000 ms over 5 minutes | [Throttling](#throttling-http-429) |
| Near transaction limits | `SaturationShoebox` above 75% | [Throttling](#throttling-http-429) |
| 401 or 403 | `ServiceApiResult` split by `StatusCode` | [Access denied](#access-denied-401-or-403) |
| 429 | `ServiceApiResult` split by `StatusCode` | [Throttling](#throttling-http-429) |
| Deletion | `AuditEvent` log, or the activity log for the vault | [Recover a deleted vault](#recover-a-deleted-vault) or [item](#recover-a-deleted-secret-key-or-certificate) |
| Suspicious access | Defender alert or audit log | [Secret](#secret-compromise) or [key compromise](#key-compromise) |

`ServiceApiHit` gives request volume for context. Microsoft notes that the
availability alert wrongly includes long-running operations, that new alerts can
take up to 10 minutes to notify, and that a rule covering several vaults needs
them in one region.

Log ingestion and alert delivery are separate checks. Record the operation
time, ingestion time and notification time. Investigate any missing stage.
[Key Vault logging](https://learn.microsoft.com/en-us/azure/key-vault/general/logging).
Also alert on backup and restore operations.

## Access review

When to use this: on your review cadence, and after any change of consumers.

1. List assignments on the vault, including inherited ones (identity and security
   owner). Get `<vault-id>` from
   `az keyvault show --name <vault-name> --query id`. Expected: a list of
   principals and roles.

   ```sh
   az role assignment list --scope <vault-id> --include-inherited -o table
   ```

2. List assignments on single items. Expected: an empty list. Microsoft
   [does not recommend them](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide).

   ```sh
   az role assignment list --all \
     --query "[?starts_with(scope, '<vault-id>/')]" -o table
   ```

3. Compare each principal with the vault record. Expected: each has the
   narrowest data role for its task (KV-REQ-008). If not, replace the
   assignment.
4. Check the application behind each principal. Expected: only the vault's one
   application and its operators, in one region, environment and tenant
   (KV-STD-001). If another application, region or environment is there, give it
   its own vault and move its items.
5. To remove an assignment, have the named person lift the delete lock first.
   Restore it with a checked plan. Expected: the lock list shows it again.

## Vault settings check

Do this at each access review and after a vault recovery.

1. Read the vault's settings.

   ```sh
   az keyvault show --name <vault-name> --query "{bypass:properties.networkAcls.bypass, public:properties.publicNetworkAccess, rbac:properties.enableRbacAuthorization, purgeProtection:properties.enablePurgeProtection, retentionDays:properties.softDeleteRetentionInDays, accessPolicies:properties.accessPolicies, firewallIpRules:properties.networkAcls.ipRules, firewallVnetRules:properties.networkAcls.virtualNetworkRules, defaultAction:properties.networkAcls.defaultAction, endpoints:properties.privateEndpointConnections[].privateLinkServiceConnectionState.status}" -o json
   ```

2. Compare the response with the vault record. The private baseline requires
   public access `Disabled`, an `Approved` connection to the intended private
   endpoint (KV-STD-012), bypass `None`, RBAC and purge protection enabled, and the agreed
   retention period (KV-STD-002, KV-STD-003, KV-STD-004, KV-STD-005 and KV-STD-009). Default
   action `Deny`, no IP or virtual network firewall rules and an empty `accessPolicies` list
   are expected unless an approved exception says otherwise (KV-STD-002, KV-STD-004). A trusted
   service can bypass the firewall even with public access disabled.
   Check any deviation against the specific approved exception. Stop on an
   unexpected difference. Retention is fixed at creation.
3. Check the lock on the vault itself (KV-STD-008). The example requests a `CanNotDelete` lock by default.
   Direct module callers must pass `lock = {}`. Stop release if the planned parent or level is missing or unresolved.

   ```sh
   az lock list --resource-group <resource-group> --resource-name <vault-name> --resource-type Microsoft.KeyVault/vaults --query "[].{id:id,level:level}" -o table
   ```

   Confirm the lock ID belongs to the intended vault and its level is
   `CanNotDelete`. Restore a missing lock through the reviewed plan.
4. From each client network, resolve the vault hostname and compare the
   address with the intended private endpoint (KV-STD-012). Read a dummy secret with the
   authorised consumer identity, recording only its version ID. Repeat with
   an identity that lacks the data role on the same path. Confirm the vault
   refuses that identity for lack of permission. A DNS failure or timeout
   leaves the permission test inconclusive.

## Expiry and rotation

[Event Grid events](https://learn.microsoft.com/en-us/azure/event-grid/event-schema-key-vault)
include `Microsoft.KeyVault.SecretNearExpiry` and `CertificateNearExpiry`, 30
days before expiry, `KeyNearExpiry`, timed by the key's rotation policy, and
expired and new-version events. You must
[subscribe to receive them](https://learn.microsoft.com/en-us/azure/key-vault/general/event-grid-overview).
Whether a version that already exists raises an event after you subscribe is
unverified, so also keep an inventory of expiry dates.

- A secret has no expiry unless you set one, and
  [expiry does not block retrieval](https://learn.microsoft.com/en-us/azure/key-vault/secrets/about-secrets).
  Set `enabled` to false to stop retrieval.
- Secret rotation
  [is not built in](https://learn.microsoft.com/en-us/azure/key-vault/secrets/secure-secrets).
  Microsoft describes Event Grid with a function, and two credentials for no
  downtime.
- Keys support a
  [rotation policy with a minimum of seven days](https://learn.microsoft.com/en-us/azure/key-vault/general/autorotation).
- Certificates renew natively with an integrated certificate authority or when
  self-signed.
- Store certificates as certificate objects, not secrets.

### Check owners and rehearsals

When to use this: before an item reaches production, then on your review cadence.

1. List the items from a network that reaches the vault (platform operator).

   ```sh
   az keyvault secret list --vault-name <vault-name> \
     --query "[].{name:name, expires:attributes.expires}" -o table
   az keyvault key list --vault-name <vault-name> -o table
   az keyvault certificate list --vault-name <vault-name> -o table
   ```

2. Match each item to an inventory row with a named owner, expiry date, written
   rotation procedure and last rehearsal result (KV-REQ-009). Expected: no item
   without a complete row. If not, the item stays out of production.
3. Have each item owner rehearse the procedure outside production (KV-REQ-009).
   Expected: consumers work with the new version, and the old credential is
   refused where one exists. If not, fix the procedure and rehearse again.

Certificate rotation depends on the issuer, and no procedure is supplied here.
For a key, `az keyvault key rotate --vault-name <vault-name> --name <key-name>`
creates a new version. How each consuming service picks it up is not covered.

### Rotate a secret by hand

This is our recommended fallback.

1. Confirm every consumer of the secret and that each can reload it. Expected:
   the list matches the vault record.
2. Create the second credential at the target system, keeping the first valid.
   Expected: both work.
3. Add a new version of the secret. Expected: a read returns the new version ID.
4. Refresh consumers. Expected: the target system shows only the new credential
   in use. If not, keep both valid and fix the consumer.
5. Revoke the old credential at the target system, then disable the old version.
   Expected: consumers still work.

## Access denied (401 or 403)

See Microsoft's
[access troubleshooting guide](https://learn.microsoft.com/en-us/azure/key-vault/general/troubleshooting-access-issues).

1. Decide whether it is network or authorisation. Check that the client
   resolves the vault to the private address and can reach it. Public DNS
   resolving the name does not show the path works.
2. With public access disabled, data operations in the portal need an allowed
   network. Management operations still work. Do not enable public access to
   work around it.
3. Check the identity's data role. `Key Vault Contributor` gives no data access.
4. Allow for propagation.
   [Role changes can take up to 10 minutes](https://learn.microsoft.com/en-us/azure/role-based-access-control/troubleshooting).
   Changes to a managed identity's group or role membership can take several
   hours.
5. An assignment shown as "Identity not found" belongs to a deleted principal. A
   recreated identity has a new principal ID and needs a new assignment.
6. Moving a resource does not move role assignments made directly on it.
7. After a subscription moves tenant,
   [the vault is inaccessible](https://learn.microsoft.com/en-us/azure/key-vault/general/move-subscription).
   Update the vault's tenant ID, remove old policies and assignments, assign
   roles again and recreate managed identities. Azure
   [permanently deletes role assignments](https://learn.microsoft.com/en-us/azure/role-based-access-control/troubleshooting)
   on transfer. Vaults used for disk encryption cannot be moved. Plan this
   before a transfer, not after.

## Throttling (HTTP 429)

Limits apply per vault per region over 10 seconds, with a subscription limit of
five times the vault limit. Check the
[service limits](https://learn.microsoft.com/en-us/azure/key-vault/general/service-limits).
For example, they give 4,000 secret and vault transactions, and 300 combined
secret creations and certificate and key imports. Some figures on the
reliability and throttling pages conflict with that page.

1. Confirm 429 responses in metrics or logs, and which client sends them.
2. Back off exponentially, for example 1, 2, 4, 8 then 16 seconds
   ([throttling guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/overview-throttling)).
3. Reduce call frequency, cache secrets and public key material, and stagger
   deployments and restarts.
4. If demand stays high, split traffic across vaults or regions.

### Check that clients tolerate throttling

When to use this: before a consumer's release, and after an incident.

1. In a test environment, make the client's vault call return 429 with a test
   double (application owner). Expected: waits between retries grow, with no
   tight loop (KV-REQ-011). If not, do not release.
2. Use an isolated test vault. Start with an empty client cache and read a
   dummy secret. Record the time and confirm the successful read in
   [AZKVAuditLogs](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/azkvauditlogs).
   Use the test vault's full resource ID. Check the request count in the
   application as well as the read count in the vault.

   ```kusto
   AZKVAuditLogs
   | where TimeGenerated >= ago(1h) and _ResourceId =~ "<vault-id>"
   | where OperationName == "SecretGet"
   | summarize attempts=count(), successes=countif(HttpStatusCode == 200) by bin(TimeGenerated, 5m)
   ```

3. Compare equal periods of normal and higher request volume for the same
   secret. Keep the cache lifetime and client count constant. Wait for log
   ingestion. If the initial read is missing, the result is inconclusive.
   For an approved legacy setting, use the equivalent fields in
   `AzureDiagnostics`. Expect reads to follow cache refreshes rather than
   individual requests (KV-REQ-011). Investigate repeated reads or failures.

## Recover a deleted vault

[Recovery guide](https://learn.microsoft.com/en-us/azure/key-vault/general/key-vault-recovery).
Recovering needs `Key Vault Contributor`. Listing deleted vaults needs
`Microsoft.KeyVault/locations/deletedVaults/read`. Microsoft states that
permissions for soft-deleted vaults are needed **at subscription level**, so a
role on the resource group is not enough. Confirm who holds them before an
incident. Recovery works only within the retention period.

1. Get approval. Do not purge anything. A new vault cannot take the name while
   the old one is soft-deleted.
2. Find it. Expected: the vault is listed with a purge date in the future.

   ```sh
   az keyvault list-deleted --subscription <subscription-id>
   ```

3. Recover it. Expected: `az keyvault show` returns the vault.

   ```sh
   az keyvault recover --subscription <subscription-id> -n <vault-name>
   ```

4. Recreate role assignments and Event Grid subscriptions.
   [Recovery does not restore them](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview).
5. Verify the private endpoint, DNS, diagnostic settings, alerts and lock.
   Microsoft does not state the private endpoint's state after recovery.
6. Run `terraform plan` and review it before any apply. How the recovered vault
   reconciles with state is untested.
7. Test reads from each consumer and an expected denial.

## Recover a deleted secret, key or certificate

You need the matching `Secrets Officer`, `Crypto Officer` or
`Certificates Officer` role, and a path to the private endpoint. Use `key` or
`certificate` in place of `secret` for those items.

1. Find the item. Expected: it is listed.

   ```sh
   az keyvault secret list-deleted --vault-name <vault-name>
   ```

2. Recover it. Expected: the item appears in `az keyvault secret list` again,
   which can take a short while.

   ```sh
   az keyvault secret recover --vault-name <vault-name> --name <secret-name>
   ```

3. Test each consumer.

The same name cannot be reused while the item is soft-deleted. Microsoft's portal
steps on the recovery page use the legacy access policy blade. Do not change the
permission model to follow them. **Do not purge as part of recovery.**

## Recovery rehearsal

When to use this: before production use, then on your rehearsal cadence. Run it
outside production, never on a vault that holds real data. The platform operator
runs it.

Use an isolated test resource group, a unique vault name and separate
Terraform state. Follow the [pattern](../patterns/security/private-key-vault.md#build-it)
through the access and monitoring checks. Set `lock = {}` and keep
`purge_protection = true`. Use dummy data only. Record the subscription,
vault ID, agreed retention and expected recovery targets. Stop if a policy
denies the plan. The name stays reserved during retention after teardown.

1. Create a test secret with a dummy value, then record its version ID.

   ```sh
   az keyvault secret set --vault-name <test-vault> --name <test-secret> \
     --value <dummy-value> --query id
   az keyvault secret delete --vault-name <test-vault> --name <test-secret>
   ```

2. [Recover it](#recover-a-deleted-secret-key-or-certificate). Expected:
   `az keyvault secret show` returns the same version ID (KV-REQ-010). Repeat for
   keys and certificates if production vaults hold them.
3. Confirm the test subscription and vault ID again. With the lock in place,
   attempt deletion of the test vault. Expect `ScopeLocked` and confirm the
   vault still exists. Stop on any other result. A permissions error does
   not demonstrate lock enforcement.
4. With deletion authorised for this test, review and apply a plan that
   changes only the test lock (`lock = null`). Delete the test vault and
   confirm it appears in the deleted list. Check the configured deletion
   notification with the responder.
5. [Recover the vault](#recover-a-deleted-vault). Reconcile the recovered
   vault with its state, restore `lock = {}` through a reviewed plan and
   repeat the [vault settings check](#vault-settings-check). Verify the dummy
   secret version, consumer access, expected refusal and new audit events.
   Record elapsed time and compare recovered data with the rehearsal record.
6. After recording results, follow [Remove a vault](#remove-a-vault) for the
   isolated test resources. Review the destroy plan against the test state.
   Leave the vault soft-deleted until retention expires. Record its scheduled
   purge date. The rehearsal needs no purge permission.

## Backup and restore

[Backup](https://learn.microsoft.com/en-us/azure/key-vault/general/backup) is
per item, a point in time copy. There is no whole-vault backup. Microsoft's
pages conflict on how widely to use it, so follow the decision recorded for the
vault.

- Restore only works in the same Azure subscription and geography. The backup
  cannot be decrypted outside Azure.
- **A backup copy cannot be revoked.** Restrict backup and restore rights and
  protect the files.
- Backup fails above 500 versions of an item, and can time out or be throttled.
- After a restore, check versions, access and consumers.

## Zone or regional failure

[Reliability in Key Vault](https://learn.microsoft.com/en-us/azure/reliability/reliability-key-vault):

- **Zone:** redundancy is automatic in regions with availability zones. Reads have little or no downtime. Writes
  might be temporarily unavailable. Retry, because there is no failover step.
- **Region, paired in the same geography:** only Microsoft triggers failover,
  after a significant delay and on a best-effort basis. The vault might be
  unavailable for several hours. Replication is asynchronous, so recent changes
  can be lost.
- **After failover the vault is read-only.** You can list and get items, use
  keys to encrypt, decrypt, wrap, unwrap, sign and verify, and take backups. You
  cannot change vault properties, access policies or firewall settings. Private
  Link can take up to 20 minutes to work.
- **Brazil South, Brazil Southeast, West US 3 and unpaired regions** have no
  cross-region replication or failover.

If you built your own secondary vault, fail the application over to it by your
own procedure. This repository does not design one. Do not plan targets around
Microsoft-triggered failover.

### Check recovery targets before release

When to use this: before a workload that depends on the vault goes live, and
when its recovery targets change.

1. Have the workload owner record the agreed recovery time and recovery point
   for the vault (KV-REQ-012). Expected: both targets are written in the
   workload record. If not, do not release.
2. Check whether the vault's region supports Microsoft-managed failover.
   For an excluded or unpaired region, assess the workload's own recovery
   path. In an eligible region, account for an uncertain failover time,
   possible loss of recent changes, read-only access and private endpoint
   reconnection. Microsoft decides whether to initiate regional failover.
3. Rehearse the chosen recovery path against both targets, including a
   consumer read and any writes needed to resume service. Record elapsed
   time and the last recovered version. If the evidence is missing or either
   target is missed, stop release and revise the recovery design. A deleted
   vault rehearsal alone cannot demonstrate regional recovery.

## Secret compromise

1. Raise a security incident.
2. Review which items were accessed, using audit logs and any Defender alert.
3. Rotate affected secrets immediately and revoke the old credential at the
   target system. Disable the exposed version.
4. Remove the access path that was abused. Review role assignments. To delete
   one, lift the delete lock first, then restore it. Defender's response guidance
   still refers to access policy settings.

## Key compromise

Follow the order on the
[backup page](https://learn.microsoft.com/en-us/azure/key-vault/general/backup).
**Do not disable the key first**, because services that depend on it can stop.

1. Raise a security incident and get approval.
2. Revoke backup and restore rights on the vault.
3. Create a **new key**, not a new version, in a separate vault.
4. Repoint each service to the new key.
5. Verify each service.
6. Disable the compromised key.

## Check management tool versions

When to use this: now, and when a tool that manages the vault is added or
changed. Control-plane API versions before `2026-02-01`
[retire on 27 February 2027](https://learn.microsoft.com/en-us/azure/key-vault/general/migrate-api-version).
The data plane is not affected.

1. List every pipeline, script, template and person's tool that manages vaults
   (platform operator). Expected: each has a named owner.
2. Check client versions on each machine and build agent. Microsoft lists
   [Azure CLI 2.90.0 or later and Az PowerShell 16.3.0 or later](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default).

   ```sh
   az version
   ```

   ```powershell
   Get-InstalledModule -Name Az
   ```

3. Search your templates and scripts for `Microsoft.KeyVault/` and
   `api-version=`. Expected: every control-plane version is `2026-02-01` or later
   (KV-REQ-014). If not, upgrade it and plan again before 27 February 2027.

Tools you do not know about are not found by this check.

## Remove a vault

1. Confirm no consumer or encryption dependency remains, using the vault record
   and audit logs. Get approval.
2. Apply with `lock = null` after reviewing the plan.
3. Confirm the subscription, resource group, vault ID and Terraform state.
   Save a destroy plan and check every removal against the authorised scope.
   Stop if it includes a shared resource or any unexpected change.
   Apply only the saved plan you reviewed. Protect the plan as sensitive data.
4. Confirm the intended vault appears in the deleted list. Record the scheduled
   purge date. Investigate any unexpected removal immediately.

Deleting or destroying the vault soft-deletes it. With purge protection it stays
recoverable, and its name stays taken, until retention ends.

## Rollback

- Rotation: re-enable the old secret version while its credential is still valid.
  A revoked credential cannot be restored from the vault.
- Role assignment or lock change: assign again, or apply the lock again.
- Deletion: recover within retention.
- Purge, retention period and purge protection: no rollback.

## Not covered

Regional recovery with your own secondary vault, Managed HSM, customer-managed
key recovery for individual services, certificate rotation and certificate
authority incidents, network security perimeter operations and multiregion
synchronisation. These are gaps. The platform operator's organisation owns
writing them.

## Evidence to keep

Keep outside source control, with restricted access: approvals, times, affected
item names, review and rehearsal results and incident notes. Do not store secret
values, credentials, identifiers or addresses in this repository.
