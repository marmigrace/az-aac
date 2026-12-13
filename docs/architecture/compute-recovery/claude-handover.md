# Claude handover for compute and recovery

**Azure tests NOT RUN for all five services.** Snapshot prepared 13 December 2026 as an offline candidate for the sequence in [issue 140](https://github.com/marmigrace/az-aac/issues/140).
That issue ranks work. It grants no deployment authority.
Use the exact reviewed revision and a clean working directory. Record the revision, date, operator and scope privately.

## Stop conditions before a live plan

1. Confirm owner approval for the chosen service, previous batch evidence, test window, incremental budget, rollback and deletion boundary.
   Estimate each dependency and retained cost first. Reject a test that cannot fit the remaining budget.
2. Require separate written approval for restore, failure injection, failover or return. Never use production data.
   Stop if a caller, target, identity, key or protected item is ambiguous.
3. Use existing groups, dedicated private networking, DNS, identity and monitoring. Confirm required resource providers, quotas, permissions and location support.
   Check disk export restrictions and creation-time tags on all eligible disks and interfaces. Do not modify network rules, registry bypass, identity grants, vault safeguards, shared state or runners.
4. Check the [integration list](integration.md) and [results](validation.md). Resolve review and policy gaps before live use.
   The [test harness](../../../infra/tests/azure/README.md) has no registered kit for these candidates. Do not add them to an existing deployment loop.
5. Agree the maximum acceptable loss of recent data and time to restore service. Seed a non-sensitive record with a known checksum and unique transaction key.
   Record UTC times for the last durable write, chosen recovery point, start of recovery and first correct client transaction.

## Offline compatibility

| Source and example outputs | Input to the daily Backup example | Site Recovery decision |
| --- | --- | --- |
| [Single VM](../../../infra/terraform/examples/virtual-machines/README.md) gives `id`, `location`, `zone`, `image_urn` | Pass only `id` as `source_vm_id` through a protected input file. Reconcile actual region, zone, guest, disks and vault | A separate eligible zonal fixture could reuse the VM profile. Exclude the VM protected by this Backup example |
| [Scale set](../../../infra/terraform/examples/vm-scale-sets/README.md) gives `id`, `instances`, `image_urn` | Reject the set ID. A Flexible member can have an ordinary VM ID, so inspect actual membership too | Rebuild workers and recover external state. No set or member replication in this profile |
| [Container group](../../../infra/terraform/examples/container-instances/README.md) gives `id` and `image` | Reject the group ID. Protect the durable checkpoint through its own service | Recreate the group from the approved digest and reconcile work |
| [Backup](../../../infra/terraform/examples/backup/README.md) gives `policy_id`, `protected_item_id`, `schedule` | Use for policy and job comparison only. A protected item is not a recovery point | Independent points protect against corruption. No replication input |
| [Site Recovery](../../../architecture/patterns/management/management-siterecovery-standard.md) | No outputs, source binding or state | Design only. No approved topology |

## Common procedure for the four runnable roots

Each root is under `infra/terraform/examples/<slug>/`. Use Terraform 1.17.3 and AzureRM 4.81.0 to reproduce the checked versions.
Use a separate Azure Storage backend key per service, environment and exercise. Never read another root's state.
The state owner must provide `resource_group_name`, `storage_account_name`, `container_name`, `key` and the approved identity configuration.
Set `use_azuread_auth = true`. Use Entra authentication with scoped blob data access and a federated identity where supported.
Supply credentials through the approved session, never in configuration or plan arguments.

Set `ROOT` to the absolute repository path. Set `BACKEND_FILE`, `INPUT_FILE`, `PLAN_FILE` and `PLAN_JSON` to absolute paths in a protected directory outside Git.
Choose `SLUG` from the compatibility table and `PACKAGE` from the table below.
The following commands are for the authorised operator. They were not run against Azure during preparation.

```sh
set -eu
umask 077
cd "${ROOT:?}/infra/terraform/examples/${SLUG:?}"
terraform init -input=false -lockfile=readonly -backend-config="${BACKEND_FILE:?}"
terraform validate
terraform plan -input=false -var-file="${INPUT_FILE:?}" -out="${PLAN_FILE:?}"
terraform show "${PLAN_FILE:?}"
terraform show -json "${PLAN_FILE:?}" > "${PLAN_JSON:?}"
opa eval --fail --input "$PLAN_JSON" --data "$ROOT/infra/policy-as-code/opa/$SLUG" "count(data.${PACKAGE:?}.candidate.deny) = 0"
```

| Slug | Package | Expected managed changes on first creation |
| --- | --- | --- |
| `virtual-machines` | `virtualmachines` | One `azurerm_linux_virtual_machine` |
| `vm-scale-sets` | `vmscalesets` | One `azurerm_orchestrated_virtual_machine_scale_set` |
| `container-instances` | `containerinstances` | One `azurerm_container_group` |
| `backup` | `backup` | One `azurerm_backup_policy_vm` and one `azurerm_backup_protected_vm` |

Reject a missing or additional managed resource, replacement, deletion, policy denial or unknown safety setting.
The initial Backup binding may have an unknown generated policy ID only when both resources are new. Verify that link immediately after creation.
If only the policy exists, stop and reconcile the partial change with the vault owner. Never delete it or retry blindly.
Inspect the actual resource types. Checkov, Open Policy Agent (OPA) and Azure Policy gaps remain in the [integration list](integration.md).
The scoped OPA checks inspect individual fields only. Always confirm the package and expected resources.
Apply only the reviewed saved file with `terraform apply "$PLAN_FILE"` under deployment approval.
If a change is needed, discard the plan and review a new one. Protect plan JSON like state and dispose of it through the approved process.

Record separate outcomes for provisioning, effective configuration, permitted and denied access, resilience, application results, telemetry and actual cost.
Use the [candidate readback mappings](as-built/) in a disposable integration copy only after reviewing the API versions and paths.
A successful deployment proves the resource request completed. A successful disk restore proves the selected copy can be materialised.
Only a checked transaction and reconciliation establish the workload outcome.

## Virtual Machines

Root `virtual-machines`. See the [guest runbook](../../../architecture/runbooks/virtual-machines-operations.md).

- Supply `subscription_id`, `resource_group_name`, `name`, `location`, `zone`, `size`, `image_version`, `admin_username`, `ssh_public_key`, `network_interface_id`, `subnet_id`, `identity_id` and `tags`.
- Require VM and disk creation, source interface read and join, existing identity assignment and scoped state access.
  Check the exact Canonical Ubuntu 22.04 Gen2 version, host encryption, Trusted Launch, x64 SKU, capacity and boot diagnostics.
- Bind `NIC_ID` to the reviewed `network_interface_id`. Inspect `az network nic show --ids "$NIC_ID" --query 'ipConfigurations[].{nat:loadBalancerInboundNatRules,pools:loadBalancerBackendAddressPools,public:publicIPAddress.id}'` privately.
  Check every configuration, load balancer frontend, effective route and rule. The pinned provider can omit NAT associations. Reject public administration.
- Verify named private SSH, refused public and unprivileged access, allowed patch egress and a denied destination.
  Confirm the intended identity succeeds on one permitted operation and fails on an unrelated one.
- Test guest heartbeat loss and alert clearance. Verify patching and Defender coverage. Rebuild on a separate interface and compare a client transaction.
  Restore the previous route only after write reconciliation. Retire only owned test compute after resolving Backup retention.
  Check orphaned disks and costs. Keep the external interface and identity.
- Retain `vm-model.json`, `vm-access.md`, `vm-heartbeat.md`, `vm-rebuild.md` and `vm-cleanup-cost.md`.

## VM Scale Sets

Root `vm-scale-sets`. See the [worker runbook](../../../architecture/runbooks/vm-scale-sets-operations.md).

- Supply `subscription_id`, `resource_group_name`, `name`, `location`, `zones`, `size`, `capacity`, `image_version`, `admin_username`, `ssh_public_key`, `subnet_id`, `identity_id` and `tags`.
  Start above the minimum to test one removal. Use a small approved `minimum`, `desired` and `maximum` with quota for upgrades. Never deploy the boundary-test maximum.
- Require scale set, instance and extension management, subnet join, identity assignment, health and autoscale read access.
  Check actual zone placement, model versions, private interfaces, encrypted hosts, instance tags, residual disks and manual upgrade mode.
  Query Azure Monitor autoscale separately. Only desired capacity is sent to the service.
- Check permitted and denied identity access on a new worker. Install the approved local health responder on each test guest. Expect the bare guest to lack it.
  Break a dependency on one canary. Confirm failed health stops the operator's rollout while a healthy worker still serves.
  Drain all possible victims, reduce by one within bounds and reconcile unique work IDs. Check operating system disk deletion or retention.
- Restore the last image, model and capacity in checked batches. Verify guest status and successful service calls before deleting owned workers.
  Preserve external records, subnet and identity.
- Retain `vmss-model.json`, `vmss-health.md`, `vmss-drain.csv`, `vmss-rollback.md` and `vmss-cleanup-cost.md`.

## Container Instances

Root `container-instances`. See the [job runbook](../../../architecture/runbooks/container-instances-operations.md).
**Stop until the registry owner and provider support questions are resolved.**

- Supply `subscription_id`, `resource_group_name`, `name`, `location`, `subnet_id`, `identity_id`, `registry_server`, `repository`, `image_digest`, `bypass_approval_reference`, `support_reference` and `tags`.
  A non-empty string cannot establish approval.
- Confirm the AzureRM path for managed identity with a private group. Require an approved registry variant with trusted services and a separate private endpoint subnet.
  Keep the current registry unchanged. Verify delegation, private DNS, outbound NAT, denied ingress including private TCP 443 and no listener or mounted volume.
- Require group lifecycle access, subnet join and identity assignment. Verify that the access owner already granted the user-assigned identity repository-conditioned read or legacy `AcrPull` as appropriate. Stop if access is missing.
  Test an unrelated repository for a conditioned grant. For registry-wide pull rights, test an ungranted registry.
- Scan and pull a fresh Linux x64 digest. Capture group events, exit codes, outbound source, negotiated TLS, peak usage and completion alert.
  Test success, failure, an explicit restart and recreation. Reconcile a single durable result even if attempts repeat.
- Stop on pull failure, unexpected access or duplicate writes. Restore the previous digest and checkpoint.
  Delete only the test group after evidence capture. Preserve the registry, external result, identity and network.
- Retain `aci-pull.json`, `aci-denials.md`, `aci-restart.md`, `aci-checkpoint.json` and `aci-cleanup-cost.md`.

## Backup

Root `backup`. See the [restore runbook](../../../architecture/runbooks/backup-operations.md).
Require separate authority to enable protection and restore.

- Supply `subscription_id`, `source_vm_id`, `vault_resource_group_name`, `vault_name`, `policy_name`, `backup_time_utc` and `retention_days`.
  Bind `SOURCE_VM_ID` to `source_vm_id`. Check `az vm show --ids "$SOURCE_VM_ID" --query '{member:virtualMachineScaleSet.id,os:storageProfile.osDisk.osType,zone:zones}'`.
  Reject membership, unsupported disks or guest, existing protection or zone-to-zone replication.
- Verify vault location and subscription, local or zone redundancy, approved encryption, soft delete, lock scope, immutability and independent Resource Guard.
  Keep locks off the service-managed snapshot group. Never lock immutability for the exercise.
- Separate source group read and list, policy management and protection enablement from restore authority.
  Review Backup Contributor on the vault for policies and Backup Operator at the vault group for enablement.
  Scope `Microsoft.Compute/virtualMachines/read` and `write` to the source. Avoid granting source deletion. For restore, review Backup Operator, target group creation rights and staging storage permissions separately.
  Prefer scoped actions where built-in contributor roles are too broad. Verify the restore operator cannot delete protection without attempting a real deletion.
- Read back Enhanced daily UTC settings, two snapshot days, effective retention, actual protected state, successful job and newest usable point.
  Restore disks to an isolated group, create a compatible guest and check boot, integrity, data age and transaction timing.
  Restore external records through their owner. Never overwrite the source.
- Preserve the last good points and policy on failure. Remove authorised temporary guest, disks and staging data only.
  Stop future protection or reduce retention only by separate owner decision. Record continuing charges and the next review.
- Retain `backup-policy.json`, `backup-jobs.json`, `backup-restore.md`, `backup-integrity.csv` and `backup-cleanup-cost.md`.

## Site Recovery

**No root, backend, state, apply or live target at the time of this handover.** A candidate Site Recovery module and example root were later added in [issue 244](../terraform-completion/244-handover.md). See the [decision and dependencies](../../../architecture/patterns/management/management-siterecovery-standard.md) and [exercise runbook](../../../architecture/runbooks/site-recovery-operations.md).

1. Obtain the recovery owner's decision on the eligible source, allowed region and distinct zones, target capacity and group, vault, cache and independent protection.
   Confirm the loss scenario, residency, subnet mappings, isolated network, encryption, change rate, time targets and cost.
   Resolve the storage soft-delete conflict and any trusted service or identity exception before building. Do not repurpose the Backup fixture.
2. Verify separate authority for replication, testing, commit and return. Stop if any required approval is missing. Verify agent support, health and point age first.
   Require an isolated test failover, restore and verify host encryption before use, then test clients and reconcile data.
3. Clean up the exercise and verify replica health and costs. A drill cannot prove real commit, reverse protection or failback.
   Withhold traffic changes until separately approved. If the original data is missing or corrupt, stop and redesign the return.
4. Keep `asr-decision.md`, `asr-readiness.json`, `asr-test-failover.md`, `asr-cleanup-cost.md` and `asr-failback.md` as distinct future records.

## Evidence boundary

Keep the named files in approved private evidence storage only. Include planned versus actual values, actor role, timestamps, result, unexplained differences and follow-up owner.
Redact identifiers and secrets before sharing any summary. Never commit state, raw plans, keys, logs or payloads.
The names above identify future evidence. No live evidence exists from this work.
