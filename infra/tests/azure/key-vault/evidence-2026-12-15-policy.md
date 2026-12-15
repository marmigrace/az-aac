# Key Vault: Azure Policy definitions evaluated by Azure, 15 December 2026

Issue #108. This was not a run of `run.sh`: that script needs a protected plan scope and digest, which this run did not have, and its policy step (5c) did not exist yet. It was a direct run with the Azure CLI by the subscription owner. East US, in a throwaway group that was deleted afterwards. Subscription, tenant and object IDs are not recorded.

## Method

Two vaults in one group. The right vault had public access off, role-based access control on, purge protection on and all four required tags. The wrong vault had public access on, access policies, no purge protection and no tags. Each of the four definitions in `infra/policy-as-code/azure-policy/key-vault/` was created at subscription scope and assigned to the group only. A scan was started with `az policy state trigger-scan`, and the states were read with `az policy state list`. Every assignment and definition was deleted afterwards.

## Result

| Definition | Right vault | Wrong vault |
| --- | --- | --- |
| GR-001 public access | Compliant | NonCompliant |
| GR-003 tags | Compliant | NonCompliant |
| GR-005 role-based access control | Compliant | NonCompliant |
| GR-006 purge protection | Compliant | NonCompliant |

The first scan took about 12 minutes. After a change to a vault, a new state took about 5 to 15 minutes. GR-003 first read NonCompliant on the right vault because it then held only one of the four tags. It read Compliant after the tags were corrected and a new scan finished.

## Not shown

The kit's own policy step, a run on a vault built by the kit's Terraform, and any role below subscription owner. The definition metadata still says "Unverified in Azure" for GR-005 and GR-006. The cost was not read from a bill. It is expected to be well under US$1. One purge-protected vault stays soft-deleted for 7 days and costs nothing.
