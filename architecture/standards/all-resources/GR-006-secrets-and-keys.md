---
type: guardrail
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# GR-006 Secrets and key management

Losing an encryption key can make data unreadable. Enabling [Key Vault purge protection](https://learn.microsoft.com/azure/key-vault/general/soft-delete-overview) prevents early purge during retention.
Agree the retention period before vault creation. Do not rely on immediate deletion or name reuse for recovery or cleanup.

## Requirement

Use [managed identities](GR-004-identity-and-authentication.md) where supported.
For every remaining secret, certificate or cryptographic key, the owner must define creation, storage, access, renewal, revocation, recovery and disposal.
Use an approved managed store and protect [administrative access](GR-005-least-privilege.md).
Never embed credentials in source, images, logs, outputs or evidence. Restrict and encrypt plans and state. Treat an exposed credential as compromised.
Monitor expiry and unusual use. Rotate credentials on the approved schedule and immediately after suspected exposure.

The [Key Vault standard](../key-vault.md) permits a disposable test vault exception to purge protection before creation only.
Record the isolated scope, expiry, compensating controls, approver and cleanup owner. Exclude production dependencies and persistent data.
The automated rules still deny an unprotected vault. No flag can approve an exception.

## Checks and limits

[GR-006](coverage.yaml) checks `enablePurgeProtection` on a planned AzAPI vault. The proposed Azure definition audits the same setting.
The existing KV-STD-005 rule covers that flag too. Count one result and investigate disagreement.
Purge protection cannot demonstrate secure storage, absence of leaked credentials, key rotation or successful recovery.

## Verification

1. Check the inventory, custody and recovery owner for each dependency. Stop on unprotected material or unknown vault settings.
2. In an authorised lab, rotate a synthetic credential. Confirm the new version works and the retired credential fails after the agreed overlap.
3. Recover a disposable object within retention and confirm the consuming application can use it. Never purge a live object as a test.
4. Record redacted version references, event times and test results. Block release on exposure or failed recovery, revoke compromised access and retest.

## Mapping

These decisions contribute to the National Institute of Standards and Technology (NIST)
[Cybersecurity Framework 2.0](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) outcomes PR.AA-01 and PR.DS-01.
Relevant [NIST SP 800-53 Revision 5](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf) controls include IA-5 and SC-12.
See the Microsoft cloud security benchmark v1 [IM-8](https://learn.microsoft.com/security/benchmark/azure/mcsb-identity-management)
and [DP-6](https://learn.microsoft.com/security/benchmark/azure/mcsb-data-protection).
The vault flag does not establish the strength of the cryptography used under [GR-002](GR-002-encryption-and-tls.md).
