# RS-01 foundation pilot preflight

Status: **BLOCKED before authoring**. Review date: 13 December 2026 (Australia/Sydney). Main inspected: `e8b24597c974d216d879eb4db74388e7e02356df`. Preparation PR: #189. This is a single assistant's scoped readiness review, not independent autonomous-agent acceptance.

## Gate status

| Gate | Result | Evidence |
| --- | --- | --- |
| Preparation package accepted and merged | BLOCKED | PR #189 was open at the start of this run. Its documentation check failed MD041 on five staged agent files. This PR update adds headings without changing agent instructions or weakening lint rules. |
| Candidate control flow | PASS (mock only) | Reran `node --test tests/resource-standard-workflow.test.cjs` in the local preparation pack. 19 tests passed, zero failed or skipped. |
| Claude runtime and agent discovery | NOT RUN | No Claude executable or autonomous subagent dispatch capability in the current environment. |
| Local repository checkout and full checks | NOT RUN | `git ls-remote https://github.com/marmigrace/az-aac.git HEAD` failed with "Could not resolve host: github.com". |
| G0 scope | PARTIAL | Four exact existing rows and slugs identified. Existing IDs and replacement aliases must survive migration. Full variant and exception review remains open. |
| G1 source evidence | PARTIAL | Targeted primary Microsoft Learn pages opened, findings below. Not full claim coverage or independent source review. |
| G2 to G6 | NOT RUN | No standards authored, generated, registered or accepted. No live Azure access. |

## Scope inventory

| Resource register name | Standard | Existing version | Active requirement IDs | Assigned domain |
| --- | --- | --- | --- | --- |
| Virtual Network (hub-spoke landing zone) | `architecture/standards/virtual-network.yaml` | 1 | 23 | Azure networking |
| Hub-spoke platform | `architecture/standards/hub-spoke-platform.yaml` | 2 | 34 | Connectivity architecture |
| Identity and access (incl. managed identities) | `architecture/standards/managed-identity.yaml` | 2 | 19 | Microsoft Entra and workload identity |
| Secrets and keys (Key Vault) | `architecture/standards/key-vault.yaml` | 1 | 19 | Key management and recovery |

Total: 95 existing active requirement IDs. For the two version 1 standards, retain every active STD and REQ ID and the `replaces` aliases. Do not create a second requirement for an ID already represented by an alias. Split compound requirements only with next unused IDs and trace the original intent and exceptions. The two version 2 standards need evidence and traceability review, not wholesale rewrites.

## Targeted evidence and review findings

These are inputs for the author and four independent reviewer invocations in the approved pilot. They are not acceptance verdicts. Reopen the cited source and inspect the affected code before making each correction.

| ID | Severity | Existing requirement or gap | Evidence and recommended correction |
| --- | --- | --- | --- |
| RS01-01 | High | VNET-STD-003 and VNET-REQ-009: private subnet and explicit outbound access | [Default outbound access](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access). The API released after 31 March 2026 defaults new VNets to private subnets, not existing VNets. Existing VMs can retain default outbound IPs until stopped and deallocated. Keep explicit configuration and verify an actual permitted outbound path and denied unintended path. Do not assume setting the subnet flag provides egress or changes all existing VM state. |
| RS01-02 | High | VNET-STD-004 combines flow logging, storage selection and retention | [VNet flow logs](https://learn.microsoft.com/en-us/azure/network-watcher/vnet-flow-logs-overview), section Considerations. Storage must be Standard and in the VNet's region. Customer-managed storage key rotation can interrupt logging until flow logs are disabled and re-enabled. Split applicable logging, destination and retention outcomes, preserve original intent, test actual log delivery and document coverage limitations. Retention is an adopter input. |
| RS01-03 | High | HUB-STD-004 and HUB-STD-031: peered network isolation and path tests | [Service tags](https://learn.microsoft.com/en-us/azure/virtual-network/service-tags-overview) explicitly includes peered networks, connected networks and route prefixes in VirtualNetwork. [NSG overview](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview) says existing connections remain when an allow rule is removed. Resolve the existing uncertainty about the service tag, test fresh connections after a rule change, and separately address existing sessions during incident containment. NSG association is not proof of rule enforcement. |
| RS01-04 | High | MI-STD-005/006: federation trust and actual token use | [Federated credential considerations](https://learn.microsoft.com/entra/workload-id/workload-identity-federation-considerations) documents issuer, subject and a single audience; limit 20 credentials per identity or app. Keep the repository's exact-subject scope and record expected issuer, subject and audience. Read the actual credential and perform positive and negative token exchange tests under separate Azure authorisation. Existing component proof read credentials but did not execute a workload exchange. Distinguish record verification from actual authentication. |
| RS01-05 | High | MI-STD-002/007 and revocation | [Managed identity best practices](https://learn.microsoft.com/entra/identity/managed-identities-azure-resources/managed-identity-best-practice-recommendations), limitation of using managed identities for authorisation. The backend cache is per resource URI for around 24 hours; membership changes can take hours and token refresh cannot be forced. Prefer direct grants when timely permission change matters, and define target-side containment for revocation. Do not treat role removal as proof of immediate access denial. |
| RS01-06 | Medium | MI-STD-014: stale statement that no Azure test ran | `infra/tests/azure/managed-identity/evidence-2026-12-11.md`, step 6 reports a ScopeLocked refusal and CanNotDelete readback. Correct the obsolete gap while retaining limits: no credential deletion test, workload token exchange or live policy proof. [Resource locks](https://learn.microsoft.com/en-us/azure/azure-resource-manager/management/lock-resources) applies to control-plane operations and can also prevent RBAC assignment deletion. |
| RS01-07 | High | KV-STD-002/008/009: default versus optional implementation | `infra/terraform/modules/security/key-vault/variables.tf` gives the retention default as 90 days, purge protection true, and lock null. The 11 December evidence records one lock test with an explicitly configured lock. Verify each actual default and conditional resource before adding `set_by`; do not imply the lock or private endpoint is always created. [Soft delete](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview) confirms retention 7 to 90 days and immutable after creation. |
| RS01-08 | High | KV-REQ-010: recovery beyond the vault resource | [Soft delete](https://learn.microsoft.com/en-us/azure/key-vault/general/soft-delete-overview), recovery note. Recovery does not restore RBAC assignments and Event Grid subscriptions. [Recovery management](https://learn.microsoft.com/en-us/azure/key-vault/general/key-vault-recovery) identifies recovery permissions. Require a recovery record proving intended consumers can use recovered data after rebuilding dependencies. Existing lock/drift and diagnostic tests do not prove recovery. |
| RS01-09 | High | KV-REQ-014 and KV-STD-004: management API lifecycle | [API migration](https://learn.microsoft.com/azure/key-vault/general/migrate-api-version) confirms pre-2026-02-01 control-plane versions retire 27 February 2027. [RBAC default](https://learn.microsoft.com/en-us/Azure/key-vault/general/access-control-default) confirms the new-vault default does not automatically migrate existing vaults. Inventory the actual management API used by pinned providers, SDKs, scripts and CLI, and preserve data-plane version distinction. Do not infer compatibility from the Terraform provider version or perform a migration in this batch. |

## Handoff and stop condition

The coordinator must first reconcile the preparation PR, confirm the real Claude runtime can load the five specialists and exercise structured results, then run the approved pilot. Start with the exact Virtual Network row if a runtime smoke test is needed. The factual reviewer must open every applicable source (including WAF checklist sources and all defaults), the domain reviewer must reconcile the design, the security reviewer must check enforceable security outcomes, and the engineering reviewer must inspect module and control coverage. Preserve existing source approval status and independent review records.

All 95 requirements need disposition in the actual pilot. These nine findings are targeted and do not cover all requirements. Do not advance `sources_checked`, record a score or register any standard from this preflight. Existing Azure tests were read, not rerun. No new expenditure, infrastructure changes or deployments.
