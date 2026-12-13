---
type: guardrail
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# GR-005 Least privilege and privileged access

Switching [Key Vault to role-based access control](https://learn.microsoft.com/azure/key-vault/general/rbac-guide) invalidates existing access policies.
The vault owner must prepare equivalent approved grants first. Missing roles can stop applications.

## Requirement

The access owner must limit each person, workload and deployment identity to the operations, resources and duration it needs.
Review inherited roles, group memberships and data permissions together. Separate privilege approval from use.
Use time-limited elevation for administrators. Restrict emergency access to designated accounts, monitor its use and test recovery.
Remove obsolete grants when responsibilities change.

Block unjustified administrative rights and unreviewed assignments.
Where a service standard permits an alternative, record the principal, scope, reason, approval, compensating controls, review date and expiry.
A recorded exception does not prove least privilege.

## Checks and limits

The [Key Vault standard](../key-vault.md) requires Azure role-based access control (RBAC) for the data plane.
[GR-005](coverage.yaml) checks the planned AzAPI vault property `enableRbacAuthorization` and proposes an Azure audit of that flag.
The existing KV-STD-004 rule also checks the flag. Count one result for the setting and investigate disagreement.
The checks cannot evaluate effective permissions, elevation, inherited access or separation of duties.
No vault result establishes coverage of other services.

## Verification

1. Inventory every intended caller, role, operation, scope and end date. Compare the plan with approved grants. Stop on missing or unexpected permissions.
2. In an authorised lab, verify each required operation succeeds. Confirm access to an unrelated object and privilege escalation are denied.
3. Verify privileged access ends on schedule. Record effective permissions, redacted test results, reviewer and review date.
4. If approval or scope changes, revoke unnecessary grants and repeat the checks. Restore required access using reviewed roles.

## Mapping

These decisions contribute to the National Institute of Standards and Technology (NIST)
[Cybersecurity Framework 2.0](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf) outcome PR.AA-05.
Relevant [NIST SP 800-53 Revision 5](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf) controls include AC-2, AC-5 and AC-6.
See the Microsoft cloud security benchmark v1 [PA-2 and PA-7](https://learn.microsoft.com/security/benchmark/azure/mcsb-privileged-access).
RBAC enablement supplies only a prerequisite for the permission review.
