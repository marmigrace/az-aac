# Pattern completion and Claude deployment handover

**Hold Azure work.** Point-in-time handover (13 December 2026): the changes for [issue 233](https://github.com/marmigrace/az-aac/issues/233)
are for offline review. They carry no deployment or release approval.
Deleting an example can interrupt a shared service, leave chargeable resources or remove recovery data.
The infrastructure owner must approve the exact scope, plan, cost and cleanup before a live test.

## What changed

The [catalogue](../../../architecture/pattern-catalogue.md) now includes all 45 previously planned choices.
There are 75 patterns for 74 resources. Identity has two choices and a shared runbook.
The [coverage report](../../../COVERAGE.md) counts 60 modules across 56 deployable resources.
It counts supporting components once per resource. The nine existing Azure test records predate this delivery.
They do not establish that these changes work in Azure.

- The 28 deployable choices add 23 primary implementations and five components. Event Grid adds a further primary implementation.
  The Azure Monitor example uses the existing diagnostic setting module. The 30 new roots each have a separate provider lock.
- The other 17 choices describe operational or administrative designs. Sixteen have no resource group deployment in this register.
  The broader identity design reuses the existing identity component. Host attachment and permissions remain separate.
- There are 49 new procedures, including [Blob Storage](../../../architecture/runbooks/blob-storage-operations.md),
  [Service Bus](../../../architecture/runbooks/service-bus-operations.md), Event Grid, private connectivity and network inspection.
  All 12 Service Bus requirements now have a disposition. No pattern is excluded from the inheritance check.
- The independent technical comparisons cover 51 patterns, 49 new procedures and 29 new modules with their examples, plus the diagnostic setting example.
  The [review records](../../../scripts/requirements_reviewed.json) track changed requirement wording for 46 patterns, 24 primary modules and 26 procedures.
  Unchanged fingerprints and supporting components do not create new entries. The records carry no owner or source approval.
- The 29 associated standards retain all 458 requirements. The reviewers traced 79 settings to primary modules and five prerequisites to components.
  Runbooks address 423 applicable checks. The remaining 35 exclusions state when to reassess the requirement.
  The [guardrail register](../../../architecture/standards/all-resources/coverage.yaml) records all 87 new gaps.
  Policy coverage remains partial for 12 resources. See the separate [control mapping pilot](../../../architecture/standards/control-mappings/guide.md) for its limits.

## Reproduce the offline checks

Use a clean checkout of the reviewed commit. Verify the approved toolchain and dependencies first.
Follow the [dependency inventory procedure](../dependency-inventory.md) twice and compare the results.
The inventory on this change returned incomplete with 187 gaps. Match the provider against independently reviewed supplier evidence.
Stop before live work if the dependencies for the selected root remain unverified.
Use the [source register](../../../sources/README.md) to resolve open claims. Matching an excerpt cannot establish that it applies to this deployment.

```sh
python3 scripts/check.py
python3 scripts/check_control_mappings.py
python3 scripts/pending_reviews.py
```

The following example checks the Event Grid pair with mock providers. Substitute one pair from the table at a time.
Use a local provider mirror for disconnected work. The example lock must remain unchanged.

```sh
set -eu
module=infra/terraform/modules/integration/event-grid
example=infra/terraform/examples/event-grid
terraform -chdir="$module" init -backend=false -input=false
terraform -chdir="$example" init -backend=false -input=false -lockfile=readonly
for root in "$module" "$example"
do
  terraform -chdir="$root" validate
  terraform -chdir="$root" test
done
```

## Before any live plan

1. Check [issue 140](https://github.com/marmigrace/az-aac/issues/140) and the [earlier batch handover](reconciliation.md).
   Preserve the sequence and prior proof requirement for the ranked work. Confirm separate authority for anything outside those batches.
   Issue 140 proposes a shared allowance under $20. Confirm the currency, period, prior spend and remaining balance with the owner.
   Stop if any are unknown. Estimate the entire window, dependencies, retained capacity and cleanup against that balance.
   When the minimum service charge or test duration cannot fit, record a cost blocker. Never downsize away the feature under test.
2. Confirm the exact subscription, supported region, zones, service tier, quota, naming, non-overlapping network, DNS and authorised roles.
   Use one isolated test group, synthetic inputs and a timed stop. No Azure test kit was added.
   Never add these examples to an existing deployment loop or use the mock identifiers as inputs.
3. Use the example root from a fresh authorised checkout. Keep state in its own protected backend.
   Keep credentials, inputs, plans, identifiers and raw output outside Git. Use short-lived access and limit state readership.
   Stop for failed dependency checks, unapproved public access, surprises in the plan, replacement or a change to shared infrastructure.
4. Obtain approval for the saved plan. Follow the linked procedure and collect separate evidence for configuration, authorised and denied access, telemetry and recovery.
   Get specific approval for destructive exercises, data restoration, role changes and chargeable follow-on work.
5. Reconcile service contents before cleanup. Remove only authorised test resources and the disposable group.
   Preserve the shared network, identities, evidence and state needed for recovery. Check retained services, locks, soft deletion, orphaned resources and billing again.

## Per-service checks

The two numbers are the module and example mock cases in this delivery. A dash indicates an existing module.
The procedure links include failure handling, rollback and the evidence required. Each live check below remains outstanding.
A dependency outside the stated scope needs its own owner and approval.

### Connectivity and operations

| Example | Module / example cases | Scope and live check |
| --- | ---: | --- |
| [regional-traffic-management](../../../infra/terraform/examples/regional-traffic-management/README.md) | 14 / 3 | Connect with a trusted client, verify the application certificate and drain one backend. New requests must reach another healthy instance. [Procedure](../../../architecture/runbooks/regional-traffic-management-operations.md) |
| [bastion](../../../infra/terraform/examples/bastion/README.md) | 16 / 2 | Open a native client session to a test VM. Repeat with a user who lacks guest access and confirm the guest refuses the connection. [Procedure](../../../architecture/runbooks/bastion-operations.md) |
| [nat-gateway](../../../infra/terraform/examples/nat-gateway/README.md) | 15 / 2 | From the associated test subnet, compare the source address at a permitted destination. Verify the separate filter blocks a disallowed destination. [Procedure](../../../architecture/runbooks/nat-gateway-operations.md) |
| [virtual-wan](../../../infra/terraform/examples/virtual-wan/README.md) | 15 / 2 | After separate connection approval, test a permitted prefix and a prohibited spoke pair in both directions. Compare effective routes at both ends. [Procedure](../../../architecture/runbooks/virtual-wan-operations.md) |
| [ddos-protection](../../../infra/terraform/examples/ddos-protection/README.md) | 14 / 3 | Check the effective protection status for each address. Exercise the notification route with a test alert and confirm receipt. Do not generate attack traffic. [Procedure](../../../architecture/runbooks/ddos-protection-operations.md) |
| [network-watcher](../../../infra/terraform/examples/network-watcher/README.md) | 16 / 3 | Flow logging only. Generate one permitted and one denied synthetic flow on a supported path. Locate records by time and endpoints in protected storage. [Procedure](../../../architecture/runbooks/network-watcher-operations.md) |
| [automation](../../../infra/terraform/examples/automation/README.md) | 14 / 2 | Run a read-only probe on the intended worker. Check worker identity, denied access to an unrelated target and central job output. [Procedure](../../../architecture/runbooks/automation-operations.md) |
| [chaos-studio](../../../infra/terraform/examples/chaos-studio/README.md) | 12 / 2 | Workspace definition only. Validate the scope against the target inventory. Rehearse the stop and recovery procedure as a tabletop exercise without starting a fault. [Procedure](../../../architecture/runbooks/chaos-studio-operations.md) |
| [diagnostic-setting](../../../infra/terraform/examples/diagnostic-setting/README.md) | – / 8 | Existing vault and workspace. Generate a permitted vault operation. Locate it in AZKVAuditLogs and verify alert receipt separately. [Procedure](../../../architecture/runbooks/azure-monitor.md) |

### Data and recovery

| Example | Module / example cases | Scope and live check |
| --- | ---: | --- |
| [database-engines-on-vms](../../../infra/terraform/examples/database-engines-on-vms/README.md) | 7 / 3 | SQL VM registration only. Compare the registered VM ID and licence with the approved host. Restore a synthetic database separately and check a committed transaction. [Procedure](../../../architecture/runbooks/database-engines-on-vms-operations.md) |
| [mysql](../../../infra/terraform/examples/mysql/README.md) | 17 / 3 | Write a synthetic transaction over TLS and verify the application role cannot alter another schema. Restore to an earlier point and compare records. [Procedure](../../../architecture/runbooks/mysql-operations.md) |
| [managed-redis](../../../infra/terraform/examples/managed-redis/README.md) | 12 / 3 | Read a known record, invalidate its test key and refill it through the application. Deny a client without data access. [Procedure](../../../architecture/runbooks/managed-redis-operations.md) |
| [database-migration-service](../../../infra/terraform/examples/database-migration-service/README.md) | 7 / 3 | Rehearse a small transfer and compare row counts, hashes and application totals. Record elapsed time and confirm the original source remains recoverable. [Procedure](../../../architecture/runbooks/database-migration-service-operations.md) |
| [data-explorer](../../../infra/terraform/examples/data-explorer/README.md) | 16 / 3 | Ingest a synthetic batch, query it by batch ID and reconcile the count. Verify an unrelated principal cannot query the database. [Procedure](../../../architecture/runbooks/data-explorer-operations.md) |
| [databricks](../../../infra/terraform/examples/databricks/README.md) | 14 / 3 | Run a small governed query from approved classic compute. Verify an unassigned user cannot read the dataset and compute terminates as intended. [Procedure](../../../architecture/runbooks/databricks-operations.md) |
| [data-lake-storage](../../../infra/terraform/examples/data-lake-storage/README.md) | 23 / 3 | Write a synthetic partition, test list and read separately, then deny access to a sibling directory. Verify an overwrite can be reconstructed. [Procedure](../../../architecture/runbooks/data-lake-storage-operations.md) |
| [managed-disks](../../../infra/terraform/examples/managed-disks/README.md) | 10 / 2 | Mount a test disk, write a known file and verify it through a separate recovery copy. Check that an export request is refused. [Procedure](../../../architecture/runbooks/managed-disks-operations.md) |
| [elastic-san](../../../infra/terraform/examples/elastic-san/README.md) | 11 / 3 | New volume group and endpoint on an existing SAN. Connect one authorised test initiator and check an unrelated host cannot connect. Verify multipath status and a restored test file separately. [Procedure](../../../architecture/runbooks/elastic-san-operations.md) |
| [container-storage](../../../infra/terraform/examples/container-storage/README.md) | 4 / 3 | AKS installer only. Run a disposable job with a checkpoint outside the node. Recreate a test pod on another node and verify it resumes from that checkpoint. [Procedure](../../../architecture/runbooks/container-storage-operations.md) |
| [netapp-files](../../../infra/terraform/examples/netapp-files/README.md) | 9 / 2 | Account and pool only. After separate volume approval, mount with a permitted client, deny an unrelated client and recover a known file to a different volume. [Procedure](../../../architecture/runbooks/netapp-files-operations.md) |
| [managed-lustre](../../../infra/terraform/examples/managed-lustre/README.md) | 10 / 3 | Mount from one test node, verify the intended permissions and compare an exported result and its metadata with the local copy. [Procedure](../../../architecture/runbooks/managed-lustre-operations.md) |

### Compute, integration and AI

| Example | Module / example cases | Scope and live check |
| --- | ---: | --- |
| [app-service](../../../infra/terraform/examples/app-service/README.md) | 19 / 3 | From a private client request a versioned health page and a backend read. Confirm the same request from a public client fails. [Procedure](../../../architecture/runbooks/app-service-operations.md) |
| [functions](../../../infra/terraform/examples/functions/README.md) | 23 / 3 | Submit a synthetic event twice. Verify one business change, a durable checkpoint and refusal of a write outside the permitted store. [Procedure](../../../architecture/runbooks/functions-operations.md) |
| [batch](../../../infra/terraform/examples/batch/README.md) | 13 / 2 | Submit a bounded test job after both endpoints are ready. Compare its output hash and verify a disallowed submitter is refused. [Procedure](../../../architecture/runbooks/batch-operations.md) |
| [vm-image-builder](../../../infra/terraform/examples/vm-image-builder/README.md) | 22 / 3 | Image template only. Under separate build authority, boot a disposable VM from the candidate and compare package inventory, startup health and image provenance with the approved manifest. [Procedure](../../../architecture/runbooks/vm-image-builder-operations.md) |
| [devtest-labs](../../../infra/terraform/examples/devtest-labs/README.md) | 14 / 2 | Shutdown schedule only. On a disposable target compare the scheduled UTC time with the observed power state and a successful restart. Check unrelated targets remain unchanged. [Procedure](../../../architecture/runbooks/devtest-labs-operations.md) |
| [api-center](../../../infra/terraform/examples/api-center/README.md) | 13 / 2 | Evaluation service only. Verify the selected tier and restrict inventory access. Register one sanitised definition, find it by version as a reader and verify an unauthorised user cannot publish a replacement. [Procedure](../../../architecture/runbooks/api-center-operations.md) |
| [app-configuration](../../../infra/terraform/examples/app-configuration/README.md) | 16 / 2 | Publish a synthetic label to a canary. Confirm refresh, denial of runtime writes and safe client behaviour while the test store is unreachable. [Procedure](../../../architecture/runbooks/app-configuration-operations.md) |
| [event-grid](../../../infra/terraform/examples/event-grid/README.md) | 19 / 2 | Standard namespace and topic. Publish a unique event and consume it privately. Reject one test event and locate its dead letter. Replay it twice and verify one downstream change. [Procedure](../../../architecture/runbooks/event-grid-operations.md) |
| [ai-services](../../../infra/terraform/examples/ai-services/README.md) | 13 / 2 | Submit a synthetic form and compare required fields with labelled values. Confirm an unassigned identity is denied and uncertain fields reach review. [Procedure](../../../architecture/runbooks/ai-services-operations.md) |

## Stop conditions for specific services

- For MySQL, inject the same ephemeral bootstrap secret at plan and apply. Keep it out of files.
  For Data Lake Storage, confirm the recovery decision and test the alternate recovery path.
  The deployment identity must have no direct or inherited storage account key read permission. The provider can put returned keys into state.
- For Data Explorer, arrange a separately authorised unlock for database and ingestion setup. Restore and verify the read-only lock before the batch test.
- For Elastic SAN, verify private access on the existing SAN and the approved, current exception for unencrypted iSCSI.
  For Network Watcher, use a dedicated empty storage account without existing lifecycle rules.
- API Center, VM Image Builder and Chaos Studio use incremental templates. Check the deployed service independently of its deployment record.
  The examples retain nested resources. Record ownership and confirm their removal separately. Do not launch an image build or inject a fault on this authority.
- Event Grid needs private connectivity, a queue subscription, permissions and dead-letter storage before publishing.
  The Monitor example creates only a diagnostic setting. A successful plan establishes neither log arrival nor alert delivery.
- [Hub-spoke](../../../architecture/patterns/networking/hub-spoke-platform.md) composes the existing network modules in the
  [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md).
  A separate module would duplicate peering ownership. Confirm the approved flow matrix, inspection routes and return paths.
  Use the [inspection](../../../architecture/runbooks/network-security-inspection-operations.md)
  and [private connectivity](../../../architecture/runbooks/private-connectivity-operations.md) procedures.
- [Site Recovery](../../../architecture/patterns/management/management-siterecovery-standard.md) stayed at design stage in this handover (a candidate module and example root were later added in [issue 244](../terraform-completion/244-handover.md)).
  The recovery owner must approve a supported source, two different zones in one region, target capacity, isolated test network,
  vault, replication policy and compatible independent recovery method. Do not attach VM or disk backup to that zonal replication source.
  Obtain separate decisions for failover, commit, reprotection and failback.

## What Claude returns

Keep private records under `<service>/<commit>/<date>/` with separate plan review, readback, client checks, recovery and cleanup files.
Compare the deployed settings with each applicable standard ID. Record unsupported checks explicitly because these examples have no new as-built kit.
Return the reviewed commit, service, date, operator role and a sanitised reference to the private evidence.
Record pass, fail, blocked or not run for each check, with the observed result and expected result.
Include the last durable write, recovered point, first correct transaction, alert receipt time, actual cost, residual resources and next owner.
Keep failed or incomplete tests visible. Record a new Azure proof only through the approved evidence process.
