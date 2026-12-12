# Set 4 resource standards (RS-07 and RS-08)

Set 4 adds seven standards to the 43 on main after [PR #203](https://github.com/marmigrace/az-aac/pull/203).
This update reconciles Set 4 at `006665e` with main at `4405161`.
The standards need independent review and owner acceptance under [issue #198](https://github.com/marmigrace/az-aac/issues/198).

## Delivered

| Batch | Standard | Must | Should | Sampled claims |
| --- | --- | ---: | ---: | ---: |
| RS-07 | [DDoS Protection](../../architecture/standards/ddos-protection.md) | 14 | 1 | 3 |
| RS-07 | [Defender for Cloud](../../architecture/standards/defender-for-cloud.md) | 14 | 1 | 4 |
| RS-07 | [Entra External ID](../../architecture/standards/entra-external-id.md) | 16 | 1 | 9 |
| RS-08 | [Network Watcher](../../architecture/standards/network-watcher.md) | 12 | 2 | 4 |
| RS-08 | [Automation](../../architecture/standards/automation.md) | 16 | 1 | 6 |
| RS-08 | [Backup](../../architecture/standards/backup.md) | 17 | 1 | 5 |
| RS-08 | [Site Recovery](../../architecture/standards/site-recovery.md) | 14 | 2 | 5 |
| Total | Seven resource standards | 103 | 9 | 36 |

The YAML, corresponding Markdown and claims are in their canonical paths. Each includes the version 2 requirements, applicability, verification, WAF mappings, defaults where appropriate, and implementation gaps. The regenerated catalogue covers 50 of 74 entries. This count measures document presence only.

## Key assurance boundaries

- DDoS Protection: per-IP effective coverage, unsupported services, tier economics, attack-status alerts and application-layer defence. No attack simulation or paid service enablement.
- Defender for Cloud: foundational posture is distinct from workload threat protection. Paid plan, scanning, runtime and alert evidence need separate verification.
- External ID: separate customer tenant, actual MFA compatibility, default-domain bypass, token validation, customer-level authorisation, irreversible location and tenant recovery limitations.
- Network Watcher: supported flow-log coverage, legacy migration, record arrival, packet-capture access and irreversible instance deletion. VNET-STD-004 remains the shared network flow-log requirement.
- Automation: compatible private-only hybrid execution, local-auth exceptions, webhook credential handling, supported runtimes, repeatable jobs and recovery.
- Backup: vault and workload compatibility, redundancy selection before protection, protected recovery points, separately owned Resource Guard, soft delete and irreversible immutability locking.
- Site Recovery: target capacity, independent backup, isolated drill network, reprotection and return. Zone-to-zone does not recover from regional loss.

## Validation

The author consulted 24 distinct product pages and the five WAF checklists on Microsoft Learn. The 36 short quotations are sampled evidence, not comprehensive or independent source assurance. The standard-specific facts files record unresolved checks and implementation gaps. No Microsoft recommendation comparison is marked complete.

## Reconciliation on 13 December 2026

The independent comparison found only seven added standard paths across the 74 resource rows.
All other row values, including priorities and Azure evidence, match main.
The combined register retained all 1,737 existing URLs, added five candidates and preserved the 13 source approvals.

| Check | Result |
| --- | --- |
| Standards and coverage generators | Both native Python generators ran with `--write` and passed again in check mode. |
| Links, documents, public safety and plain writing | Passed. |
| Standards, patterns and coverage tests | 65 focused tests passed. |
| Live claims | All 36 quotations across the seven pages passed. The checker matched quotations and covered the cited links. |
| Full catalogue scan | All 39 standards with facts files passed. The 11 earlier standards without files failed. Follow up under #194 and #191. |
| Repository checks | The documents, registers, pattern mapping and traceability checks passed. Local Terraform provider setup failed because the runner denied its Unix socket. Check the GitHub validation result on the updated branch. |

## Private Link pattern

The [Private Link pattern](../../architecture/patterns/networking/privatelink-standard.md#requirement-inheritance) now records the 16 requirements from the [private connectivity standard](../../architecture/standards/private-connectivity.md).
The writer preserved the original pattern IDs and described each verification task.
A different reviewer checked every mapping before recording the wording fingerprints.
The pattern check went from 17 errors to zero. Four other patterns retain their existing pending status.
The live claims check also passed for the pattern. No test exercised a deployed network path.

## What remains

Confirm all material product claims, compare the seven standards with the security and reliability guidance, and review the implementation gaps.
Owner acceptance and source approvals remain separate.
[Issue #205](https://github.com/marmigrace/az-aac/issues/205) tracks the other 24 resources and Event Grid inheritance.
The foundation pilot and programme assurance remain open.
