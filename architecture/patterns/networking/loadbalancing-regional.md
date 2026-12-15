---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Balance private TCP connections inside one region

Guidance version 0.1, 13 December 2026. Proposed owner is the networking service owner. Azure tests have not run for this profile.

**Changing the frontend address can strand clients using cached records. Retain the previous listener while clients move.**

## Use this pattern?

Use one internal Standard frontend with a TCP rule and probe on 443. The application team supplies healthy backends and terminates TLS.
[Established TCP connections can continue when a single backend probe fails](https://learn.microsoft.com/en-us/azure/load-balancer/load-balancer-custom-probe-overview).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-networking.md) and the [reference architecture](../../reference-architectures/networking/regional-traffic-management-platform.md) to check fit.
Choose the gateway for regional web routing and inspection, or the load balancer for regional transport traffic.

| Outside this profile | Decision |
| --- | --- |
| You need global routing or Kubernetes ingress, which are outside this design. | Revisit the service choice with the workload owner before committing capacity. |

Estimate rules, bytes processed and spare backend capacity against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/networking/regional-traffic-management/README.md) through its [example](../../../infra/terraform/examples/regional-traffic-management/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/regional-traffic-management/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `tags`, `subnet_id` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Refer inspection to the network owner. Use an application gateway for web routing or filtering. Confirm the frontend subnet has space and each backend permits the probe. | Networking service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Changing the frontend address can strand clients using cached records. Retain the previous listener while clients move.
Keep the previous listener available until backend health and client reconnection have been demonstrated.

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Balance private TCP connections inside one region. The service owner checks the scope and operations checks the outcome.](../../diagrams/networking-loadbalancing-regional-logical.drawio.svg)

[Editable logical view](../../diagrams/networking-loadbalancing-regional-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Refer inspection to the network owner. Use an application gateway for web routing or filtering. Confirm the frontend subnet has space and each backend permits the probe.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/regional-traffic-management` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/networking/regional-traffic-management` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Check subnet capacity for a dynamic frontend address and confirm the backend, return route and probe owners. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Have the pool owner attach healthy test backends and verify the probe.
6. Connect with a trusted client, verify the application certificate and drain one backend. New requests must reach another healthy instance.

## Requirement inheritance

Apply the [resource standard](../../standards/regional-traffic-management.md) at the stated level. The [operating procedure](../../runbooks/regional-traffic-management-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| RT-STD-001 | Inherited | [Operator check 001](../../runbooks/regional-traffic-management-operations.md) applies. Record listener protocol, routing and web inspection requirements. |
| RT-STD-002 | Inherited | [`RT_STD_002_private_only`](../../../infra/terraform/modules/networking/regional-traffic-management/tests/baseline.tftest.hcl). Confirm the live result in check 002. |
| RT-STD-003 | Inherited | [Operator check 003](../../runbooks/regional-traffic-management-operations.md) applies. Test denied direct access for proxy ingress and permitted source paths for transport load balancers. |
| RT-STD-004 | Inherited | [Operator check 004](../../runbooks/regional-traffic-management-operations.md) applies. Review required probe sources, listener ports and separate platform management rules. |
| RT-STD-005 | Inherited | [Operator check 005](../../runbooks/regional-traffic-management-operations.md) applies. Review assignments and separation of security policy ownership. |
| RT-STD-006 | Inherited | [Operator check 006](../../runbooks/regional-traffic-management-operations.md) applies. Test client and backend legs for proxies or endpoint encryption for pass-through traffic. |
| RT-STD-007 | Not applicable | This private TCP profile has no public frontend or application gateway. |
| RT-STD-008 | Inherited | [Operator check 008](../../runbooks/regional-traffic-management-operations.md) applies under the condition in the standard. Observe new and existing TCP and UDP behaviour as applicable. |
| RT-STD-009 | Inherited | [Operator check 009](../../runbooks/regional-traffic-management-operations.md) applies. Record zone support, backend placement, failure scenarios and load tests. |
| RT-STD-010 | Inherited | [Operator check 010](../../runbooks/regional-traffic-management-operations.md) applies. Record failure injection, drain or reconnection behaviour and measured recovery. |
| RT-STD-011 | Inherited | [Operator check 011](../../runbooks/regional-traffic-management-operations.md) applies. Verify backend health, logs, metrics and tested alerts reach the approved destination. |
| RT-STD-012 | Not applicable | This private TCP profile has no public frontend or application gateway. |
| RT-STD-013 | Not applicable | This private TCP profile has no public frontend or application gateway. |
| RT-STD-014 | Inherited | [Operator check 014](../../runbooks/regional-traffic-management-operations.md) applies. Record current support, provider compatibility and migration path. |
| RT-STD-015 | Inherited | [Operator check 015](../../runbooks/regional-traffic-management-operations.md) applies. Record reviewed diff, rollback steps, probes and allowed and denied tests. |
| RT-STD-016 | Inherited | [Operator check 016](../../runbooks/regional-traffic-management-operations.md) applies. Reconcile actual charges and load tests with the tier and scaling configuration. |

## Run it

When the client handshake fails, compare the probe result with a direct application check. Inspect backend membership and subnet rules before changing the probe.
Use the [recovery procedure](../../runbooks/regional-traffic-management-operations.md). Return traffic to the previous frontend, restore pool membership and compare new connections with successful application responses.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/loadbalancing-regional.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
