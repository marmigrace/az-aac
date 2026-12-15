# RS-01 first independent review wave (2026-12-12)

Status: every completed review returned BLOCK. Ten of 16 reviews finished; six stopped on the weekly usage limit (virtual-network facts, security and implementation; key-vault facts, security and implementation). None of the repairs below is applied. This branch is based on main at b6adbd2, and main has since changed the same four standards and claims files (see the checkpoint note in the pull request).

## Blocking and medium findings

- **hub-spoke HUB-STD-007/008, claim C11:** the hub-spoke page lists "Allow forwarded traffic" inside the gateway steps and again for network virtual appliances. The candidate says no page ties gateway use to forwarded traffic. Restore the dependency, fix C11, add the appliance quote.
- **hub-spoke HUB-STD-004:** verify demands an explicit deny rule on each subnet's network security group, but AzureFirewallSubnet does not support one. Scope the check.
- **hub-spoke HUB-STD-035:** WAF code CO:14 does not fit, and the one-peering and no-own-gateway limits come from pages not in `source`. Fold into HUB-STD-008 or remap and add sources.
- **hub-spoke implementation:** `default.note` on 007/008 says no Terraform variable exists, but the reference landing zone has the three peering variables. OPA HUB_STD_008 denies `use_remote_gateways` unless false, which conflicts with 035. A new ID 035 also needs the pattern inheritance table, requirements_reviewed.json, as-built.yaml and release manifest.
- **managed-identity MI-STD-003/012:** nothing restricts who can write federated identity credentials. Add a must.
- **managed-identity MI-STD-005/006:** no approved-issuer requirement.
- **managed-identity MI-STD-014/012:** lock removal is not alerted. `lock = null` needs a recorded exception. The Azure run proved one CLI delete only.
- **managed-identity MI-STD-020:** drop the direct-assignment speed clause (no source), name the documented `revokeTokens/action`, add SE:12, bound the scope with an exception. Also missing from `infra/tests/azure/managed-identity/as-built.yaml` (would fail test_azure_run_script.py) and the pattern disposition table.
- **virtual-network VNET-STD-003:** a preview-labelled feature is made a universal must. Resolve general availability or state the constraint.
- **virtual-network VNET-STD-002:** association of a network security group is checked, rule content is not.
- **key-vault KV-STD-027/028:** 027 duplicates REQ-013 and STD-006 and the responder link was lost. 028 and REQ-014 are circular and have no expiry after 2027-02-27.
- **all:** none of the reviewers could open the five Well-Architected checklists, so `sources_checked` was left unadvanced and WAF code fits are unverified.

## Low findings, claims

Fragment quotes C22, C52, C57, C58 (managed-identity) and C31 (hub-spoke). Claim C26 URL, MI-STD-005 source page, KV verify text carrying "not checked" disclaimers, stale "has not been run" statements in the managed-identity test kit README, ManagedIdentity.md and tftest, and the KV tftest label KV-STD-007 that should read KV-REQ-007.

Connector quote check: 250 of 250 claims PASS (`connector-quote-check-2026-12-12.tsv`). That shows the words are on the page, not that the claims are right. `check_claims.py` was blocked (HTTP 403).
