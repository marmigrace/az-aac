---
type: runbook
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Azure Key Vault operations and recovery runbook

Maturity: guidance. **No step in this runbook has been tested**, and the
Terraform module has not been tested in Azure. Rehearse outside production
before relying on it.

## Scope

Access loss, throttling, expiry and rotation, deletion recovery, backup,
regional failure and compromise, for a vault designed from the
[private Key Vault pattern](../patterns/security/private-key-vault.md).

The [Terraform module](../../infra/terraform/modules/security/key-vault/main.tf)
manages the vault, its private endpoint and DNS zone group, and optionally
diagnostic settings and a delete lock. It does not manage secrets, keys,
certificates, role assignments, alerts or Event Grid subscriptions. A change
made in the portal or CLI can differ from state. Plan before the next apply, and
stop if the plan replaces or destroys the vault.

## Roles

Generic roles; no person or team is assigned.

| Role | Responsibility |
| --- | --- |
| Platform operator | Vault configuration, alerts and recovery |
| Item owner | Secrets, keys and certificates, rotation and expiry |
| Application owner | Caching, retries, repointing and validation |
| Network owner | Private endpoint, DNS and client paths |
| Identity and security owner | Role assignments, incidents and exceptions |
| Approver | Authorises recovery, purge, key replacement and failover; adopter input |

## Prerequisites

- Inputs the adopting organisation supplies: recovery targets, alert
  thresholds, approvers, escalation path and communication channel.
- A record of the vault's region, tier, retention period, purge protection,
  consumers and item owners.
- A diagnostic setting to a Log Analytics workspace.
  [Logging is not on by default](https://learn.microsoft.com/en-us/security/benchmark/azure/baselines/key-vault-security-baseline),
  and the module creates none until you set `diagnostic_settings`. After
  creating one, allow
  [up to 90 minutes](https://learn.microsoft.com/en-us/azure/key-vault/general/migrate-api-version)
  for logs.
- Recovery rights agreed in advance (see the recovery sections). Rights for
  soft-deleted vaults are needed
  [at subscription level](https://learn.microsoft.com/en-us/azure/key-vault/general/key-vault-recovery).
- A network path to the private endpoint for data operations.
- Management tools on supported versions. Control-plane API versions before
  `2026-02-01`
  [retire on 27 February 2027](https://learn.microsoft.com/en-us/azure/key-vault/general/migrate-api-version);
  Microsoft lists
  [Azure CLI 2.90.0 or later and Az PowerShell 16.3.0 or later](https://learn.microsoft.com/en-us/azure/key-vault/general/access-control-default).
  The data plane is not affected.

Never put secret values in tickets, logs, evidence or this repository.

## Signals and alerts

Microsoft's
[recommended alerts](https://learn.microsoft.com/en-us/azure/key-vault/general/alert).
Confirm or replace each threshold for your workload. Metric names come from the
[monitoring reference](https://learn.microsoft.com/en-us/azure/key-vault/general/monitor-key-vault-reference).

| Concern | Metric | Microsoft's suggested condition |
| --- | --- | --- |
| Availability | `Availability` | Below 100% |
| Latency | `ServiceApiLatency` | Average above 1000 ms, 5-minute period, checked every minute |
| Saturation | `SaturationShoebox` | Above 75%, and above its dynamic average |
| Errors | `ServiceApiResult`, split by `StatusCode` | Above dynamic average |
| Volume | `ServiceApiHit` | Context only |

Microsoft notes that the availability alert wrongly includes long-running
operations, that new alerts can take up to 10 minutes to notify, and that a
rule covering several vaults needs them in one region.

Audit events are in the `AuditEvent` category, in the `AzureDiagnostics` or
`AZKVAuditLogs` table. Logs arrive
[at most 10 minutes after the operation](https://learn.microsoft.com/en-us/azure/key-vault/general/logging).
Also alert on backup and restore operations, and consider
[Microsoft Defender for Key Vault](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-key-vault-introduction),
which is paid.

## Expiry and rotation

[Event Grid events](https://learn.microsoft.com/en-us/azure/event-grid/event-schema-key-vault)
include `Microsoft.KeyVault.SecretNearExpiry` and `CertificateNearExpiry`, 30
days before expiry; `KeyNearExpiry`, timed by the key's rotation policy; and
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

Manual secret rotation, as our recommended fallback:

1. Confirm every consumer of the secret and that each can reload it.
2. Create the second credential at the target system, keeping the first valid.
3. Add a new version of the secret.
4. Refresh consumers and confirm they use the new credential.
5. Revoke the old credential at the target system, then disable the old version.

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
   [Role changes can take up to 10 minutes](https://learn.microsoft.com/en-us/azure/role-based-access-control/troubleshooting);
   changes to a managed identity's group or role membership can take several
   hours.
5. An assignment shown as "Identity not found" belongs to a deleted principal. A
   recreated identity has a new principal ID and needs a new assignment.
6. Moving a resource does not move role assignments made directly on it.
7. After a subscription moves tenant,
   [the vault is inaccessible](https://learn.microsoft.com/en-us/azure/key-vault/general/move-subscription):
   update the vault's tenant ID, remove old policies and assignments, assign
   roles again and recreate managed identities. Azure
   [permanently deletes role assignments](https://learn.microsoft.com/en-us/azure/role-based-access-control/troubleshooting)
   on transfer. Vaults used for disk encryption cannot be moved. Plan this
   before a transfer, not after.

## Throttling (HTTP 429)

Limits apply per vault per region over 10 seconds, with a subscription limit of
five times the vault limit. Check the
[service limits](https://learn.microsoft.com/en-us/azure/key-vault/general/service-limits);
for example, 4,000 secret and vault transactions, and 300 combined secret
creations and certificate and key imports. Some figures on the reliability and
throttling pages conflict with that page.

1. Confirm 429 responses in metrics or logs, and which client sends them.
2. Back off exponentially, for example 1, 2, 4, 8 then 16 seconds
   ([throttling guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/overview-throttling)).
3. Reduce call frequency, cache secrets and public key material, and stagger
   deployments and restarts.
4. If demand stays high, split traffic across vaults or regions.

## Recover a deleted vault

[Recovery guide](https://learn.microsoft.com/en-us/azure/key-vault/general/key-vault-recovery).
Recovering needs `Key Vault Contributor`; listing deleted vaults needs
`Microsoft.KeyVault/locations/deletedVaults/read`. Microsoft states that
permissions for soft-deleted vaults are needed **at subscription level**, so a
role on the resource group is not enough. Confirm who holds them before an
incident. Recovery works only within the retention period.

1. Get approval. Do not purge anything. A new vault cannot take the name while
   the old one is soft-deleted.
2. Find it.

   ```sh
   az keyvault list-deleted --subscription <subscription-id> --resource-type vault
   ```

3. Recover it.

   ```sh
   az keyvault recover --subscription <subscription-id> -n <vault-name>
   ```

4. Recreate role assignments and Event Grid subscriptions.
   [Recovery does not restore them](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview).
5. Verify the private endpoint, DNS, diagnostic settings and lock. Microsoft
   does not state the private endpoint's state after recovery.
6. Run `terraform plan` and review it before any apply. How the recovered vault
   reconciles with state is untested.
7. Test reads from each consumer and an expected denial.

## Recover a deleted secret, key or certificate

You need the matching `Secrets Officer`, `Crypto Officer` or
`Certificates Officer` role, and a path to the private endpoint.

```sh
az keyvault secret list-deleted --vault-name <vault-name>
az keyvault secret recover --vault-name <vault-name> --name <secret-name>
```

Use `key` or `certificate` in place of `secret` for those items. The same name
cannot be reused while the item is soft-deleted. Microsoft's portal steps on the
recovery page use the legacy access policy blade; do not change the permission
model to follow them.

**Purge is permanent.** It needs purge permission and is blocked by purge
protection. Do not purge as part of recovery.

## Backup and restore

[Backup](https://learn.microsoft.com/en-us/azure/key-vault/general/backup) is
per item, a point in time copy; there is no whole-vault backup. Microsoft's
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

- **Zone:** redundancy is automatic. Reads have little or no downtime; writes
  might be temporarily unavailable. Retry; there is no failover step.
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

## Secret compromise

1. Raise a security incident.
2. Review which items were accessed, using audit logs and any Defender alert.
3. Rotate affected secrets immediately and revoke the old credential at the
   target system. Disable the exposed version.
4. Remove the access path that was abused. Defender's response guidance still
   refers to access policy settings; for this pattern, review role assignments.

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

## Remove a vault

Deleting or destroying the vault soft-deletes it. With purge protection it stays
recoverable, and its name stays taken, until retention ends. Confirm no consumer
or encryption dependency remains before removal. The module's `lock` input adds
a `CanNotDelete` lock on the vault; it is off by default.

## Not covered

Managed HSM, customer-managed key recovery for individual services, certificate
authority incidents, network security perimeter operations and multiregion
synchronisation. These are gaps.

## Evidence to keep

Keep outside source control, with restricted access: approvals, times, affected
item names, validation results and incident notes. Do not store secret values,
credentials, identifiers or addresses in this repository.
