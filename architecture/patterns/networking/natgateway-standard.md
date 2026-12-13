---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Prepare a fixed outbound address for one subnet

Guidance version 0.1, 13 December 2026. Proposed owner is the networking service owner. Azure tests have not run for this profile.

**Replacing the public address breaks external allowlists. Keep the previous address reserved through the rollback window.**

## Use this pattern?

Pair a StandardV2 gateway with a matching static public address. Keep subnet association separate so the network owner controls cutover.
[A default UDR to an appliance or gateway overrides NAT internet connectivity](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-overview).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-networking.md) and the [reference architecture](../../reference-architectures/networking/nat-gateway-platform.md) to check fit.
Subnets need outbound internet access from stable addresses.

| Outside this profile | Decision |
| --- | --- |
| Traffic is force-tunnelled to an appliance or gateway, the network is a secured Virtual WAN hub, or the subnet is a gateway subnet, hosts SQL Managed Instance or has Basic SKU resources. | Revisit the service choice with the workload owner before committing capacity. |

Estimate gateway hours, public address and traffic volume against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/networking/nat-gateway/README.md) through its [example](../../../infra/terraform/examples/nat-gateway/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/nat-gateway/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `tags`, `public_ip_name`, `idle_timeout_minutes` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Check the effective default route, target allowlist, region support and peak concurrent connections. A forced tunnel needs a different egress design. | Networking service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Replacing the public address breaks external allowlists. Keep the previous address reserved through the rollback window.
[StandardV2 needs compatible public IPs](https://learn.microsoft.com/en-us/azure/nat-gateway/nat-sku).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Prepare a fixed outbound address for one subnet. The service owner checks the scope and operations checks the outcome.](../../diagrams/networking-natgateway-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/networking-natgateway-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Check the effective default route, target allowlist, region support and peak concurrent connections. A forced tunnel needs a different egress design.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/nat-gateway` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/networking/nat-gateway` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Confirm the new public address and the subnet owner’s cutover and reversal plan. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Have the network owner associate the disposable subnet and check its filters.
6. From the associated test subnet, compare the source address at a permitted destination. Verify the separate filter blocks a disallowed destination.

## Requirement inheritance

Apply the [resource standard](../../standards/nat-gateway.md) at the stated level. The [operating procedure](../../runbooks/nat-gateway-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| NAT-STD-001 | Inherited | [Operator check 001](../../runbooks/nat-gateway-operations.md) applies. Inspect subnet associations against the approved egress topology. |
| NAT-STD-002 | Inherited | [Operator check 002](../../runbooks/nat-gateway-operations.md) applies. Inspect effective routes and observe source addresses from representative clients. |
| NAT-STD-003 | Inherited | [Operator check 003](../../runbooks/nat-gateway-operations.md) applies. Run permitted and denied destination tests through the actual filtering path. |
| NAT-STD-004 | Inherited | [`NAT_STD_004_matching_static_address`](../../../infra/terraform/modules/networking/nat-gateway/tests/baseline.tftest.hcl). Confirm the live result in check 004. |
| NAT-STD-005 | Inherited | [Operator check 005](../../runbooks/nat-gateway-operations.md) applies. Review role assignments on gateways, subnets, public IPs and routes. |
| NAT-STD-006 | Inherited | [Operator check 006](../../runbooks/nat-gateway-operations.md) applies. Confirm negotiated encryption or a documented GR-002 exception. |
| NAT-STD-007 | Inherited | [`NAT_STD_007_gateway_tier`](../../../infra/terraform/modules/networking/nat-gateway/tests/baseline.tftest.hcl). Confirm the live result in check 007. |
| NAT-STD-008 | Inherited | [Operator check 008](../../runbooks/nat-gateway-operations.md) applies. Record concurrent connections, destination distribution, headroom and IP allocation. |
| NAT-STD-009 | Inherited | [Operator check 009](../../runbooks/nat-gateway-operations.md) applies. Confirm associations, allowlists, observed addresses and application reconnection. |
| NAT-STD-010 | Inherited | [Operator check 010](../../runbooks/nat-gateway-operations.md) applies. Verify supported metrics, connection demand, thresholds and tested alert delivery. |
| NAT-STD-011 | Inherited | [Operator check 011](../../runbooks/nat-gateway-operations.md) applies. Demonstrate detection and investigation of a configuration change. |
| NAT-STD-012 | Inherited | [Operator check 012](../../runbooks/nat-gateway-operations.md) applies. Record supported configuration and reviewed provider change plan. |
| NAT-STD-013 | Not applicable | The profile starts with a new gateway. |
| NAT-STD-014 | Inherited | [Operator check 014](../../runbooks/nat-gateway-operations.md) applies. Compare measured connections, IP allocation and processed data with the estimate. |

## Run it

On outbound timeouts compare the effective route, connection volume and remote allowlist. Distinguish port pressure from a remote refusal.
Use the [recovery procedure](../../runbooks/nat-gateway-operations.md). Restore the last approved subnet association and route, then reconnect clients. Verify the source at the destination before releasing any address.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/natgateway-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
