---
type: pattern
maturity: buildable
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Private secrets and key store with Azure Key Vault

Buildable, version 0.2, 2026-12-09. Owner role: secrets and key platform owner
(recommended, not appointed).

The [11 December 2026 deployment](../../../infra/tests/azure/key-vault/evidence-2026-12-11.md)
verified the vault settings, an approved private endpoint connection, delete
lock enforcement and correction of firewall bypass drift. The
[diagnostics run](../../../infra/tests/azure/key-vault/evidence-2026-12-11-diagnostics.md)
found 14 `AZKVAuditLogs` rows for the test vault. It used the subscription
owner's access. Private client DNS, consumer permissions, alert delivery,
rotation and recovery still need separate tests.

## Use this pattern?

You get one Azure Key Vault and its private endpoint, for one application,
region and environment. The
[Terraform module](../../../infra/terraform/modules/security/key-vault/README.md)
wraps the Azure Verified Module `avm-res-keyvault-vault` 0.13.2, which is before
version 1.0. It fixes these settings:

- Azure role-based access control (RBAC) for data access, not access policies.
- Public network access off, and network rules that deny by default
  ([GR-001](../../standards/all-resources/GR-001-network-isolation.md)).
- A private endpoint with a private DNS zone group.
- Soft delete on.
- Access for virtual machine deployment, disk encryption and template
  deployment off.
- Four required tags on the vault and private endpoint
  ([GR-003](../../standards/all-resources/GR-003-mandatory-finops-tags.md)).

You do not get secrets, keys, certificates, role assignments, alerts, event
subscriptions, rotation, backup, Microsoft Defender, a subnet, a DNS zone or
application integration. Audit logging and the delete lock are off until you set
them. Changing the fixed settings needs architecture review.

Use it when an application needs a managed store for secrets, keys or
certificates, its clients have a private path to Azure, and someone owns each
item. Examples, none tested, are third-party API credentials read with a managed
identity, or a customer-managed key for one service. Platform context is in the
[secrets and key management reference architecture](../../reference-architectures/security/secrets-key-management-platform.md).
`KV-STD` and `KV-REQ` numbers are requirements in the
[Key Vault resource standard](../../standards/key-vault.md).

| Do not use it when | Why | Instead |
| --- | --- | --- |
| You store configuration values or customer content | Microsoft says [not to store customer content in Key Vault](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault) | A configuration or data store. Assess [App Configuration](../../reference-architectures/integration/azure-app-configuration-platform.md) |
| The target service accepts Microsoft Entra authentication | Microsoft [prefers it to a stored credential](https://learn.microsoft.com/en-us/azure/key-vault/general/overview-throttling) | Managed identity direct to the target service |
| You need a single-tenant hardware security module (HSM) | A vault is not one. Managed HSM is a separate resource | A separate Managed HSM design (none exists here) |
| A client needs a public path | The module has no public access input | Fix DNS, routing or the endpoint. An approved GR-001 exception needs another way to deploy |

The main costs are private endpoints, log ingestion, Defender, HSM-protected
keys and operating effort. Microsoft says
[extra vaults add no cost](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets).
Pricing was not checked.

### What you supply

These are the variables of the
[single-service root](../../../infra/terraform/examples/key-vault/README.md),
plus two things it needs. The module's
[variables.tf](../../../infra/terraform/modules/security/key-vault/variables.tf)
holds the validation rules. The role names are generic, and no one is appointed.

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name` (root only), `location` | Target subscription, existing resource group and region | Platform operator |
| `tenant_id` | The Microsoft Entra tenant, as a lowercase GUID | Identity and security owner |
| `name` | Globally unique, 3 to 24 letters, numbers or hyphens. Starts with a letter, no trailing or double hyphen | Platform operator |
| `tags` | Non-blank `cost_centre`, `owner`, `environment` and `data_classification` | Governance owner |
| `private_endpoint_subnet_id`, `private_dns_zone_id` | An existing subnet in `location` and an existing `privatelink.vaultcore.azure.net` zone (the Azure public cloud name) | Network owner |
| `sku_name` | `standard` (default) or `premium` for HSM-protected keys | Platform operator |
| `soft_delete_retention_days` | 7 to 90, default 90. **Fixed at creation** | Approver |
| `purge_protection` | Default true. **Cannot be turned off once on** | Approver |
| `log_analytics_workspace_id` | Supply the workspace ID in the example root. Leave `diagnostic_settings` empty to avoid duplicate settings (step 3) | Monitoring owner |
| `lock` | Default null, which creates no lock. Set `{}` (step 3) | Platform operator |
| `trusted_service_access_enabled` | Default false. True only with an approved exception that names a listed Azure service that needs it. The `KV_STD_003` policy rule still denies the plan, because no exception route is built | Identity and security owner |
| `enable_telemetry` | Default false. Azure Verified Module usage telemetry | Platform operator |
| Deployer identity | Rights to create the resources. A lock needs [`Microsoft.Authorization/locks/*`](https://learn.microsoft.com/azure/azure-resource-manager/management/lock-resources#who-can-create-or-delete-locks). Other rights are not defined here | Identity and security owner |
| State backend | An approved remote backend, with separate state for each vault | Platform operator |

Also supply recovery time and point objectives, alert thresholds, an alert
action group, approvers and an escalation path.

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| `purge_protection` | Once on, [nobody can disable or override it](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview). A deleted vault stays, and its name stays taken, until retention ends. Setting `false` later does not turn it off | Keep it on, including for rehearsals. The [policy rule](../../../infra/policy-as-code/opa/key-vault/KV_STD_005.rego) rejects `false` even for a test vault |
| `soft_delete_retention_days` | It [cannot be changed after creation](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview). It sets how long you can recover a deleted vault or item | Agree the number before the first apply |
| Purge, without purge protection | The vault or item is permanently lost | Do not purge. Restrict purge permission |
| `name`, `location`, `resource_group_name` | We infer a change replaces the vault (untested). The old vault is soft-deleted with its items, and the new one is empty | Reject plans that replace or destroy the vault. Build a second vault and move consumers |
| Backup of an item | [A backup copy cannot be revoked](https://learn.microsoft.com/en-us/azure/key-vault/general/backup) | Record a backup decision per vault |
| Moving the subscription to another tenant | The vault becomes [inaccessible](https://learn.microsoft.com/en-us/azure/key-vault/general/move-subscription) and role assignments are [permanently deleted](https://learn.microsoft.com/en-us/azure/role-based-access-control/troubleshooting) | Plan it first. See the [runbook](../../runbooks/key-vault.md#access-denied-401-or-403) |
| Region | Brazil South, Brazil Southeast, West US 3 and unpaired regions have [no cross-region replication or failover](https://learn.microsoft.com/en-us/azure/reliability/reliability-key-vault) | Check your recovery targets before you choose |

## Logical diagram

**Private Key Vault, logical view.** The diagram includes external client paths that still need testing. Version
0.2, 2026-12-09, owner as above.
[Source](../../diagrams/private-key-vault-logical.mmd). Related:
[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md)
(recommended, not accepted).

```mermaid
flowchart LR
  app["External: application with managed identity"]
  operator["External: operators and deployment tooling"]
  identity["External: Microsoft Entra ID and role assignments"]
  arm["External: Azure Resource Manager"]
  dns["External: private DNS zone"]
  logs["External: Log Analytics workspace"]
  subgraph subnet["Trust boundary: private endpoint subnet (external)"]
    pe["In code: private endpoint"]
  end
  subgraph service["Trust boundary: Key Vault service, outside the subnet"]
    vault["In code: vault<br/>public network access disabled, Azure RBAC"]
  end
  app -->|"get token"| identity
  app -.->|"resolve name"| dns
  app -->|"secret and key operations"| pe
  operator -->|"data operations"| pe
  operator -->|"manage vault"| arm
  arm -->|"control plane"| vault
  pe -->|"Private Link"| vault
  vault -.->|"audit logs, only if set"| logs
  classDef incode stroke-width:4px
  classDef external stroke-width:1px,stroke-dasharray:5 5
  class pe,vault incode
  class app,operator,identity,arm,dns,logs external
```

Legend: "In code" is what the module is designed to configure. "External" comes
from someone else. Subgraphs are trust boundaries. In words, applications get a
token, resolve the name and reach the vault through the private endpoint, while
management goes through Azure Resource Manager.

## Assumptions, dependencies and constraints

This pattern assumes one region and clients that can use Microsoft Entra ID.

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| Terraform 1.11 or later (below 2.0), AzureRM 4.81 or later (below 5.0) and AzAPI 2.12 or later (below 3.0) | Platform operator | The local checks in step 2 pass |
| Subnet, `privatelink.vaultcore.azure.net` zone, zone links and routes | Network owner | The vault name resolves to a private address from every client network |
| A network path to the private endpoint for operators and pipelines that add items | Network owner | A secret list succeeds from that network |
| A Log Analytics workspace and a monitor action group | Monitoring owner | Step 6 passes |
| Role assignments. Nobody can read or write data until granted | Identity and security owner | Step 8 passes |

The vault firewall applies
[only to data plane operations](https://learn.microsoft.com/en-us/azure/key-vault/general/network-security),
so management through Azure Resource Manager still works. The
[public DNS name still resolves](https://learn.microsoft.com/en-us/azure/key-vault/general/private-link-service)
with a private endpoint. The trusted-services bypass, if on,
[applies even with public access disabled](https://learn.microsoft.com/en-us/azure/key-vault/general/network-security),
unless a network security perimeter in `SecuredByPerimeter` mode overrides it.
Azure DevOps is not a trusted service. A vault allows
[64 private endpoints](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits).

## Build it

The component tests above cover part of this procedure. Verify your backend,
deployment identity and alert configuration separately.

1. **Decide and record.** The platform operator records the application, region,
   environment, tenant, name, tier, retention days and purge protection. The
   approver agrees the retention days (KV-STD-009) and purge protection.
   - List existing vaults and compare them with the vault records. Repeat for
     each subscription you use.

     ```sh
     az keyvault list --subscription <subscription-id> \
       --query "[].{name:name, location:location, tags:tags}" -o table
     ```

   - It worked if the new vault serves exactly one application, region,
     environment and tenant, and no other application will use it (KV-STD-001).
   - Compare your recovery targets with the
     [regional behaviour](../../runbooks/key-vault.md#zone-or-regional-failure).
     If it cannot meet them, stop. This pattern has no other regional design.
2. **Run the local checks** in `infra/terraform/examples/key-vault/`. It worked
   if all pass. They use mock providers.

   ```sh
   terraform init -backend=false
   terraform validate
   terraform test
   ```

3. **Plan and check.** Put the values from "What you supply" in a
   `terraform.tfvars` file outside Git. The example root calls the
   [diagnostic-setting module](../../../infra/terraform/modules/management/diagnostic-setting/README.md)
   when a workspace ID is present (KV-STD-011). Use the following inputs for
   a new vault. For an existing setting, check its destination and agree
   any migration with the owner before applying.

   ```hcl
   lock                       = {}
   purge_protection           = true
   log_analytics_workspace_id = "<workspace-resource-id>"
   diagnostic_settings        = {}
   ```

   Configure the backend, initialise, and save the plan.

   ```sh
   terraform plan -var-file=terraform.tfvars -out=<file>
   terraform show <file>
   terraform show -json <file> > plan.json
   ```

   - It worked if the plan creates the vault, private endpoint, DNS zone group
     and lock, plus one diagnostic setting sending `AuditEvent` to the chosen
     workspace in `Dedicated` mode.
   - Check that the planned retention equals the agreed days (KV-STD-009) and
     purge protection is on.
   - Reject a plan that replaces or destroys the vault. No policy rule checks
     this, so a person reads the plan.
   - Run the [policy checks](../../../infra/policy-as-code/KeyVault.md) from the
     repository root. It worked if both report no failure. A plan with no vault
     also passes, so confirm the vault is in the plan.

     ```sh
     opa eval --input <path-to>/plan.json --data infra/policy-as-code/opa/key-vault \
       --fail-defined 'data.keyvault.guardrails.deny[_]'
     checkov -f <path-to>/plan.json --framework terraform_plan \
       --external-checks-dir infra/policy-as-code/checkov/key-vault/checks \
       --check 'CKV_AAC_KV_*' --skip-download
     ```

   - Both files are sensitive. Never commit them, state or real IDs.

4. **Apply that file** once your change approval allows it. It worked if the
   apply finishes without errors.

   ```sh
   terraform apply <file>
   ```

   Confirm the root output `diagnostic_setting_name` names the expected
   setting. A missing output calls for a check of the workspace input.

5. **Confirm what Azure holds.**

   ```sh
   az keyvault show --name <vault-name> --query "{id:id, tags:tags,
     days:properties.softDeleteRetentionInDays,
     purge:properties.enablePurgeProtection,
     rbac:properties.enableRbacAuthorization,
     public:properties.publicNetworkAccess,
     bypass:properties.networkAcls.bypass}"
   az network private-endpoint show --name pep-<vault-name> \
     --resource-group <resource-group> --query tags
   az lock list --resource-group <resource-group> \
     --resource-name <vault-name> \
     --resource-type Microsoft.KeyVault/vaults -o table
   ```

   It worked if all of these are true. Keep the `id` as `<vault-id>`.
   - Retention equals the agreed days (KV-STD-009). If not, stop before storing
     anything. Only a new vault can change it.
   - Purge protection and RBAC are `true`, public access is `Disabled` and
     bypass is `None`.
   - Both tag outputs show the four keys with non-blank values (KV-REQ-007).
   - The lock list shows a `CanNotDelete` lock (KV-STD-008).

6. **Prove the audit logs and create the alerts.** The monitoring owner does
   this, with a named responder in the action group.
   1. Confirm delivery of a known audit event (KV-STD-006, KV-STD-011).
      Use the vault ID from step 5. Match the operation and time to a test
      request. An empty result does not prove that no requests occurred.
      For an approved legacy setting, adapt the queries to `AzureDiagnostics`.

      ```kusto
      AZKVAuditLogs
      | where TimeGenerated >= ago(24h) and _ResourceId =~ "<vault-id>"
      | project TimeGenerated, OperationName, HttpStatusCode
      | order by TimeGenerated desc
      ```

   2. Create one metric alert for each row below. The metrics and the first
      three thresholds are
      [Microsoft's suggestions](https://learn.microsoft.com/en-us/azure/key-vault/general/alert).
      You supply the counts and the other error codes.

      | Alert | `--condition` value |
      | --- | --- |
      | Availability (KV-REQ-013) | `avg Availability < 100` |
      | Latency (KV-REQ-013) | `avg ServiceApiLatency > 1000` |
      | Saturation (KV-REQ-013) | `avg SaturationShoebox > 75` |
      | Errors (KV-REQ-013) | `count ServiceApiResult > <count> where StatusCode includes <codes>` |
      | Access failures (KV-STD-006) | `count ServiceApiResult > <count> where StatusCode includes 401 or 403` |

      ```sh
      az monitor metrics alert create --name <alert-name> \
        --resource-group <resource-group> --scopes <vault-id> \
        --window-size 5m --evaluation-frequency 1m \
        --condition "<condition>" --action <action-group-id>
      ```

   3. Create two log search alerts for this vault (KV-STD-006).
      Use the [audit table](https://learn.microsoft.com/en-us/azure/azure-monitor/reference/tables/azkvauditlogs)
      and send both alerts to the named responder. For access failures,
      apply the agreed count and evaluation window.

      ```kusto
      AZKVAuditLogs
      | where _ResourceId =~ "<vault-id>"
      | where HttpStatusCode in (401, 403)
      ```

      For item deletion, alert on any matching event. Use the status code
      to distinguish an attempt from a successful deletion.

      ```kusto
      AZKVAuditLogs
      | where _ResourceId =~ "<vault-id>"
      | where OperationName in ("SecretDelete", "KeyDelete", "CertificateDelete")
      ```

   4. Create an activity log alert on vault deletion (KV-STD-006).
      Scope it to the vault from step 5. Check the event status before
      starting recovery. A blocked deletion can also generate an event.

      ```sh
      az monitor activity-log alert create --name <alert-name> \
        --resource-group <resource-group> \
        --scope <vault-id> \
        --condition category=Administrative and operationName=Microsoft.KeyVault/vaults/delete \
        --action-group <action-group-id>
      ```

   5. Send a test notification from the action group in the portal. It worked if
      the named responder acknowledges it (KV-REQ-013). Step 11 tests the access
      failure and item deletion alerts. Confirm the log and metric rules
      separately so one notification cannot mask a failed rule. The
      [rehearsal](../../runbooks/key-vault.md#recovery-rehearsal) tests vault
      deletion.
7. **Turn on Defender for Key Vault** (KV-STD-010). The identity and security
   owner does this. It is
   [paid](https://learn.microsoft.com/en-us/azure/defender-for-cloud/defender-for-key-vault-introduction),
   and this command changes the plan for the whole subscription. Get approval
   first. A non-production environment may skip it only when the security owner
   records acceptance of the risk.

   ```sh
   az security pricing create --name KeyVaults --tier standard \
     --subscription <subscription-id>
   az security pricing show --name KeyVaults \
     --subscription <subscription-id> --query pricingTier
   ```

   It worked if the second command returns `Standard`.
8. **Assign data roles** at vault scope (KV-REQ-008). The identity and security
   owner picks the narrowest role from the
   [RBAC guide](https://learn.microsoft.com/en-us/azure/key-vault/general/rbac-guide):
   - Applications: `Key Vault Secrets User` to read secrets. For keys,
     `Key Vault Crypto User` or `Key Vault Crypto Service Encryption User`.
   - Item owners: `Key Vault Secrets Officer`, `Key Vault Crypto Officer` or
     `Key Vault Certificates Officer`.
   - People: Microsoft recommends
     [eligible, just-in-time roles with approval and multifactor authentication](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault).

   ```sh
   az role assignment create --assignee-object-id <principal-object-id> \
     --assignee-principal-type <principal-type> \
     --role "<role-name>" --scope <vault-id>
   ```

   Wait for the role to apply, which
   [can take 10 minutes](https://learn.microsoft.com/en-us/azure/role-based-access-control/troubleshooting).
   It worked if each identity can do its task and a read-only identity is
   refused a write.
9. **Name an owner for each item and rehearse rotation** before production use.
   Follow [check owners and rehearsals](../../runbooks/key-vault.md#check-owners-and-rehearsals).
   It worked if every item has a record with an owner and a passed rehearsal.
10. **Check each client** caches and backs off. Follow
    [check that clients tolerate throttling](../../runbooks/key-vault.md#check-that-clients-tolerate-throttling).
    It worked if both checks there pass.
11. **Test**, then run the
    [recovery rehearsal](../../runbooks/key-vault.md#recovery-rehearsal) outside
    production. It worked if every result matches.

    | Test | Expected result |
    | --- | --- |
    | Resolve `<vault-name>.vault.azure.net` from a client network | A private address |
    | Run `az keyvault secret list --vault-name <vault-name>` from a network with no private path | Refused |
    | Run it from a client network with an identity that has no role, often enough to pass your alert count | Refused, and the responder receives the access failure alert |
    | Create a test secret, then delete it | The responder receives the deletion alert |

## Requirement inheritance

"Inherited" means the module or this pattern carries the requirement, not that it
is met. All are recommended, not accepted.

Inherited with no further note: KV-STD-002, KV-STD-004.

| ID | Disposition | Reason |
| --- | --- | --- |
| KV-STD-001 | Inherited | You do it (step 1 and [Run it](#run-it)). The module creates one vault and cannot decide how vaults are divided. |
| KV-STD-003 | Inherited | The module defaults the bypass to off. Keep it off unless an approved exception names a listed Azure service that needs it. |
| KV-STD-012 | Inherited | The module takes a subnet and a private DNS zone as required inputs and creates one private endpoint with a DNS zone group, tested with mock providers. The Azure test reads the Approved endpoint connection and the private DNS A record against the endpoint address (15 December 2026, East US), both mapped to KV-STD-002. Name resolution from a client in the network is not tested. Check it ([runbook](../../runbooks/key-vault.md#vault-settings-check)). |
| KV-STD-005 | Inherited | Keep purge protection enabled. The policy has no test vault exception. |
| KV-STD-006 | Inherited | You do it (steps 3 and 6). The vault module creates no diagnostic setting by default and no alerts. |
| KV-STD-007 | Inherited | The module rejects blank required tags and passes them to the vault and private endpoint. |
| KV-STD-008 | Inherited | You do it (steps 3 and 5). The module creates no lock unless you set `lock`. |
| KV-STD-009 | Inherited | You do it (steps 1, 3 and 5). The module accepts 7 to 90 and defaults to 90. |
| KV-STD-010 | Inherited | You do it (step 7). The module does not configure Defender. |
| KV-STD-011 | Inherited | You do it (steps 3 and 6). The vault module's `diagnostic_settings` input cannot set resource-specific mode, so use the [diagnostic-setting module](../../../infra/terraform/modules/management/diagnostic-setting/README.md) with `AuditEvent` and `Dedicated` for every vault. Use that module only and leave the vault module's `diagnostic_settings` empty, so one vault does not get two settings. An existing `AzureDiagnostics` setting stays only if its owner approves. |
| KV-REQ-007 | Inherited | The module tags both resources. You check them (step 5). |
| KV-REQ-008 | Inherited | You do it (step 8 and [Run it](#run-it)). The module creates no role assignments. |
| KV-REQ-009 | Inherited | You do it (step 9). No certificate rotation procedure is supplied. |
| KV-REQ-010 | Inherited | You do it, using the [recovery rehearsal](../../runbooks/key-vault.md#recovery-rehearsal). |
| KV-REQ-011 | Inherited | You do it (step 10). Client code is outside the module. |
| KV-REQ-012 | Inherited | The [release check](../../runbooks/key-vault.md#check-recovery-targets-before-release) compares the workload recovery path with both targets. The pattern alone cannot meet this requirement. See [Gaps and limits](#gaps-and-limits). |
| KV-REQ-013 | Inherited | You do it (step 6). |
| KV-REQ-014 | Inherited | The module creates the vault with API version 2026-02-01. You check other tools ([Run it](#run-it)). |

The [coverage register](../../standards/all-resources/coverage.yaml), entry
`security/key-vault`, records partial GR-001, GR-003, GR-005 and GR-006 controls
and none for GR-002. The [policy page](../../../infra/policy-as-code/KeyVault.md)
says what each checks:

- GR-001: public network access is `Disabled` on the vault.
- GR-003: the four tags are on the vault and its private endpoint.
- GR-005: Azure RBAC is enabled on the vault (overlaps KV-STD-004, count once).
- GR-006: purge protection is enabled on the vault (overlaps KV-STD-005, count
  once).
- OPA requirement check only: firewall bypass is `None` (KV-STD-003).

## Run it

The platform operator owns configuration, alerts and recovery. Item owners own
expiry and rotation. Application owners own caching, retries and repointing.
Review cadence, thresholds and recipients are your inputs.

| Alert | Signal | Note |
| --- | --- | --- |
| Availability, latency, saturation, errors | [Metric alerts](../../runbooks/key-vault.md#signals) | Microsoft notes the availability alert wrongly includes long-running operations |
| Access failures and deletions | Metric, log search and activity log alerts from step 6 | A vault with no logs raises no item deletion alert |
| Expiry | [Event Grid events](../../runbooks/key-vault.md#expiry-and-rotation) | You subscribe yourself |
| Threats | Defender for Key Vault alerts | Routing to a responder is untested |

Make every vault change through a saved, checked plan (step 3). Portal or CLI
changes can differ from state.

| Change | How to do it safely |
| --- | --- |
| Add an application | Do not. Create another vault (step 1) |
| Add or change access | Assign at vault scope. On your review cadence, run the [access review](../../runbooks/key-vault.md#access-review) |
| Remove a role assignment | The lock [blocks deleting role assignments](https://learn.microsoft.com/azure/azure-resource-manager/management/lock-resources) in its scope. The person you name lifts the lock, removes the assignment, then applies to restore it |
| Update tools that manage the vault | Run the [tool version check](../../runbooks/key-vault.md#check-management-tool-versions) |
| Remove the vault | [Remove a vault](../../runbooks/key-vault.md#remove-a-vault) |

Who may lift the lock is your input. For recovery, use the
[runbook](../../runbooks/key-vault.md). Rehearse deletion and recovery with dummy data and purge protection enabled.

## Gaps and limits

- **No regional recovery design (KV-REQ-012).** Microsoft-managed failover is
  [triggered only by Microsoft](https://learn.microsoft.com/en-us/azure/reliability/reliability-key-vault),
  can lose recent changes and leaves the vault read-only. A design with separate
  vaults, item copies and application failover is not written. Recovery targets
  are not set.
- **Controls are partial.** No policy rule checks the private endpoint, DNS,
  reachability, encryption, TLS, the lock, retention, diagnostic logs, alerts,
  Defender or a plan that deletes the vault. Vaults declared with `azurerm`,
  `azapi_update_resource` or other tools are not matched.
- **Azure Policy:** the four definitions (GR-001, GR-003, GR-005 and GR-006)
  default to `Audit`, which does not stop creation. Azure
  [evaluated all four](../../../infra/tests/azure/evidence-2026-12-25-policy.md)
  with that effect. None is left assigned, and `Deny` was not tested.
  Microsoft also publishes
  [built-in definitions](https://learn.microsoft.com/en-us/azure/key-vault/policy-reference),
  whose effects were not checked.
- The [test kit](../../../infra/tests/azure/key-vault/README.md) checked the
  vault configuration and audit ingestion. The adopting team still needs to
  verify alert routing, private client access and recovery.
- **The lock is not a destroy guard.** We infer `terraform destroy` removes the
  lock before the vault (untested). Reject destroy plans by reading them.
- **No certificate rotation procedure**, and no rotation automation. Microsoft
  describes [Event Grid with a function](https://learn.microsoft.com/en-us/azure/key-vault/secrets/secure-secrets)
  for secrets.
- **TLS:** the module sets no minimum. Microsoft recommends
  [clients pinned to TLS 1.2 or 1.3](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault).
- **Capacity:** [transaction limits](https://learn.microsoft.com/en-us/azure/key-vault/general/service-limits)
  apply per vault and per subscription. Demand is not estimated, and no load test
  exists. Subscriptions allow
  [a limited number of role assignments](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/azure-subscription-service-limits).
- **Backup:** Microsoft's pages conflict. The
  [secure Key Vault guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/secure-key-vault)
  says to enable it. The
  [backup page](https://learn.microsoft.com/en-us/azure/key-vault/general/backup)
  limits secret backup to critical business need.
- **Not designed:** Managed HSM, customer-managed key integrations (many require
  purge protection), certificate authorities, network security perimeter and
  just-in-time access setup.
- No ADR or selection guide records the choices here. Service level agreement
  values and region and SKU availability were not checked.

## Sources

Microsoft statements link to their Microsoft Learn pages. The module uses API
version `2026-02-01`. Check other management tools against the
[API migration guidance](https://learn.microsoft.com/en-us/azure/key-vault/general/migrate-api-version). Microsoft's
[recommended stable version](https://learn.microsoft.com/en-us/azure/key-vault/general/whats-new)
was `2026-05-15` when checked. Microsoft publishes no Well-Architected service
guide for Key Vault. Our answers to other Microsoft recommendations are in the
[resource standard](../../standards/key-vault.md#also-advised-by-microsoft).
