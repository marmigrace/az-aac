# Network foundations for private service access

Use this handover for the offline review and the later Azure test.
[Issue 208](https://github.com/marmigrace/az-aac/issues/208) introduced the
DNS component. [Issue 213](https://github.com/marmigrace/az-aac/issues/213)
adds five independent components. See the [delivery briefs](../pattern-delivery/README.md)
for the other workstreams.

**Keep forwarding off in Azure.** The [reference landing zone](../../../infra/terraform/environments/reference-landing-zone/README.md)
now combines the components for offline testing. The policy still blocks inspection.
Neither path has live evidence. Keep both coverage rows as supporting components
until the owners resolve the policy and verify the service paths.

## Integrated coverage

Run `terraform init -backend=false`, `terraform validate` and `terraform test`
in the landing zone. Check [the mock scenarios](../../../infra/terraform/environments/reference-landing-zone/tests/network_composition.tftest.hcl)
alongside the component tests.

| Requirement | Configuration checked | Evidence still needed |
| --- | --- | --- |
| NSI-STD-001, NSI-STD-002 | Named firewall flows and the two subnet security group bindings | Approved matrix, effective rules and denied sessions |
| NSI-STD-004, HUB-STD-007 | Both tables point to the firewall. Forwarding is limited to the selected pair in the inspection example. | Policy decision, effective routes and symmetric traversal |
| PSC-STD-001, PSC-STD-002, PSC-STD-005 | Registry request, subnet and zone group | Target approval and private pulls |
| PSC-STD-004, PSC-STD-006 | Selected links for new and existing zones, subnet policies enabled | Resolution from each client and effective access controls |

## What you can test now

Each example calls just one module. Use the examples for mock tests only.
They have no protected backend. Never apply the synthetic inputs.

| Component and example | What to check in the plan | What remains with the owner |
| --- | --- | --- |
| [Network security group](../../../infra/terraform/examples/network-security-group/README.md) | Match each host pair, direction, port and flow reference. Deny remaining traffic for the specified peer prefixes. | Network owner checks all peer ranges, dependencies, effective rules and subnet associations. |
| [Route tables](../../../infra/terraform/examples/route-table/README.md) | Each table points to the other subnet through the same appliance IP. | Confirm the next hop, both associations and learned routes. Gateway propagation is off. Stop if required routes would disappear. |
| [Firewall policy](../../../infra/terraform/examples/firewall-policy/README.md) | Standard tier and threat intelligence set to Deny. No application grants. | Security owner reviews the risk decision, change authority, rule collections and logging. |
| [Azure Firewall](../../../infra/terraform/examples/azure-firewall/README.md) | Standard tier, policy ID, existing dedicated subnet and supplied public IP. | Network owner confirms address compatibility, capacity, cost, monitoring and zone support. |
| [Private DNS](../../../infra/terraform/examples/private-dns-zone/README.md) | One new zone and explicit resolution links. | DNS owner supplies an existing zone ID instead if a zone already exists. Verify forwarding and actual answers. |
| [Private endpoint](../../../infra/terraform/examples/private-endpoint/README.md) | One manual request for a Premium container registry and one DNS zone group. | Registry owner approves the connection. Client teams verify name resolution, private pulls, denied access and logs. |

## Reproduce the checks

Run the repository checks with `python3 scripts/check.py`. Then run all six
module and example pairs from the repository root with Terraform 1.11 or
later in major version 1 and access to the locked AzureRM 4.81.0 package.
Use a disposable checkout. No Azure sign-in is needed for these mock plans.

```sh
set -eu
for component in network-security-group route-table firewall-policy azure-firewall private-dns-zone private-endpoint
do
  for parent in infra/terraform/modules/networking infra/terraform/examples
  do
    directory="$parent/$component"
    terraform -chdir="$directory" fmt -check -recursive
    terraform -chdir="$directory" init -backend=false -input=false -lockfile=readonly
    terraform -chdir="$directory" validate
    terraform -chdir="$directory" test
  done
done
```

Record each result with the tested commit. A missing provider schema or a
blocked provider process leaves the mock plans unverified. The separate
`python3 scripts/check_private_dns_inputs.py` check exercises DNS inputs only.

### Forwarding decision

The [hub standard](../../../architecture/standards/hub-spoke-platform.yaml)
allows a recorded appliance path. The [landing zone](../../../infra/terraform/environments/reference-landing-zone/main.tf)
retains the global switch and adds a two-spoke inspection option. The
[plan policy](../../../infra/policy-as-code/opa/vnet/HUB_STD_007.rego)
requires a known false value for every retained peering.

| Proposed setting | Expected offline result |
| --- | --- |
| False, including a recorded exception | An otherwise valid overlay generates false. |
| True without an active exception | The overlay fails and generates no inputs. |
| True with an active exception | The overlay returns `BLOCKED` and generates no inputs. |
| True, missing or unknown on a retained peering | The plan policy denies it. |

Run `python3 -m pytest -q scripts/tests/test_check_overlay.py` with OPA
installed. The tests exercise the two synthetic spokes in both directions.
Discard stale generated inputs after any failed or blocked check.

## Handover for Claude and the authorised Azure operator

### Test private registry access first

1. Confirm the approved subscription, region, identities, time limit, budget, cleanup authority and protected state. Inventory resources and owners first. Stop on a second writer, an unowned record or any unexpected replacement.
2. Review a separate integration plan. Use the [VNet runbook](../../../architecture/runbooks/virtual-network.md) to check client paths, endpoint subnet policies, addresses and monitoring. The VNet owner retains subnet associations. Check the [registry runbook](../../../architecture/runbooks/acr.md) for recovery by digest.
3. Use the existing zone ID or pass the new DNS module's `id` to `private_dns_zone_id`. Pass the registry ID and subnet ID separately. Set `ownership_confirmed` only after checking the inventory. Confirm the exact target, manual approval and record ownership. Stop if the plan changes a shared resource outside the agreed scope.
4. Follow the [16 private registry checks](private-connectivity-checks.md). Verify login and data names from each intended network, a fresh pull by digest, a denied identity and a blocked public request. Leave [endpoint checks](https://github.com/marmigrace/az-aac/issues/109) and [log delivery](https://github.com/marmigrace/az-aac/issues/156) open until demonstrated.
5. Record the revision, plan digest, client role, expected and actual outcomes, sanitised evidence and cost. Remove only test-owned assets. Check shared records and other clients again. Reconcile the final inventory and residual costs. Keep actual identifiers, raw logs, state and plans private.

### Keep the inspection test blocked

Do not enable forwarding or bypass a failed policy. Before a separate test,
the network and policy owners need to agree the specific flows, peering
directions, policy checks, firewall rules and recovery steps. Demonstrate
that unrelated spokes keep their existing settings.

Review the [inspection pattern](../../../architecture/patterns/networking/firewall-standard.md)
against the approved flow matrix. Compare the firewall policy ID with the
firewall input and the actual private next hop with both routes. Check
subnet associations and effective routes before any traffic test. Prove
both directions with a fresh session, separate NSG and firewall denials,
correlated logs and a recovery exercise. A registry pull alone cannot
establish firewall traversal.
