# Network foundations for private service access

Use this handover to separate the offline review from the future Azure test.
The [programme briefs](../pattern-delivery/README.md) give each workstream its
scope. Start with [issue 208](https://github.com/marmigrace/az-aac/issues/208)
and recheck the current revision before preparing a deployment.

## What you can test now

| Component | Offline check | What it leaves open |
| --- | --- | --- |
| [Hub and spokes](../../../architecture/patterns/networking/hub-spoke-platform.md) | Reuse the current landing zone and inspect both peering directions. | The current forwarding policy blocks the inspection design. |
| [Firewall guidance](../../../architecture/patterns/networking/firewall-standard.md) | Compare the 17 requirements with effective route, rule and monitoring test cases. | An NSG, route and firewall implementation needs separate design agreement. |
| [Private Link](../../../architecture/patterns/networking/privatelink-standard.md) | Run the [DNS example checks](../../../infra/terraform/examples/private-dns-zone/README.md) in isolation. Check zone ownership first. | The DNS component creates no endpoint, record group, resolver, private client or assigned policy. |
| [Virtual Network](../../../architecture/runbooks/virtual-network.md) | Review the 23 requirements and the monitoring, change, drift and recovery procedures. | The test kit covered only one network, subnet and security group. Rehearse the dependent steps. |
| [Container Registry](../../../architecture/runbooks/acr.md) | Review the 26 requirements, recovery objectives, transport, retention and rehearsal steps. | Validate the recovery source, access by digest, denials and actual log delivery. |

## Reproduce the checks

From the repository root, run `python3 scripts/check.py`. For just the
DNS input contract, run `python3 scripts/check_private_dns_inputs.py`.
That check runs two valid inputs and nine expected rejections without a provider.
It overlaps the Terraform tests. It cannot verify planned resource settings.

Run the pinned provider checks from the example and module directories as
documented in the example. Confirm that all 14 plan tests execute. The authoring
environment blocked the provider socket, so those results are outstanding.
Keep backend, plan and state files outside source control.

## Handover for the authorised Azure test

1. Stop if the change would replace an existing shared zone or if state ownership is unclear. Use existing IDs through their owners. The DNS example has no backend. Do not apply it as supplied.
2. Confirm the approved test scope, budget, identities, resource inventory, protected state, rollback and cleanup. Obtain a reviewed root that includes the endpoint and an authorised private client.
3. Follow the [private registry test matrix](private-connectivity-checks.md) for all 16 requirements. Keep [endpoint checks](https://github.com/marmigrace/az-aac/issues/109) and [log delivery](https://github.com/marmigrace/az-aac/issues/156) open until demonstrated.
4. Record the revision, client role, expected and observed outcomes, sanitised evidence, test cost, cleanup and residual cost. Keep raw logs and identifiers private. Explicitly mark missing evidence.
5. Treat inspected spoke traffic as a separate test. Preserve the existing forwarding check. A successful DNS or registry test cannot establish firewall traversal or return routing.
