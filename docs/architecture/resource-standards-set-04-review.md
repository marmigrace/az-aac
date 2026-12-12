# Set 4 resource standards (RS-07 and RS-08)

Status: canonical draft PR pending independent review and owner acceptance. The review boundary is the pull request, not a separate candidate directory. Base: merged Set 3 PR #201, main at `fc0425da9e0a88881bc85d714d604acf152b968a`. The merged tree matches the Set 3 draft base exactly. [Issue #198](https://github.com/marmigrace/az-aac/issues/198).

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

The YAML, corresponding Markdown and claims are in their canonical paths. Each includes the version 2 requirements, applicability, verification, WAF mappings, defaults where appropriate, and implementation gaps. The register and all derived coverage views show 30 of 74 resource entries with standards after both sets are merged. This is document presence, not approval or production readiness.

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

Connector-side checks passed against the pinned version 2 schema constraints, statement rules, all ten topics, all five pillars, unique new identifiers, default inputs, and claim URL presence in the generated pages. Markdown and derived coverage views reproduce the pinned generator logic through connector-side calculations. Native generator, live quote checker and full repository validation were not run: local GitHub DNS resolution failed. Separate independent agents were unavailable. No autonomous review, Terraform, policy enforcement, runtime evidence, source approval or deployment is claimed.

Before acceptance, run the native generators and checks on the exact reviewed revision, live source verification, and independent factual, security, reliability and engineering reviews. Resolve material findings. Preserve existing source approvals, priorities and Azure proof. Owner review and manual squash merge only. Formal acceptance gates in #194, #195 and #191 remain open unless the owner explicitly revises them.
