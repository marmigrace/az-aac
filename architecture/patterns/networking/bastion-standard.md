---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Administer a VM through a private Bastion host

Guidance version 0.1, 13 December 2026. Proposed owner is the networking service owner. Azure tests have not run for this profile.

**Removing the old management route before testing guest sign-in can lock out operators.**

## Use this pattern?

Use a private-only Premium host in a dedicated AzureBastionSubnet. Separate access to the tunnel from permission to sign in to the guest.
[A new dedicated Bastion subnet requires /26 or larger](https://learn.microsoft.com/en-us/azure/bastion/configuration-settings).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-networking.md) and the [reference architecture](../../reference-architectures/networking/azure-bastion-platform.md) to check fit.
People need interactive RDP or SSH access to VMs and the organisation can operate a shared path.

| Outside this profile | Decision |
| --- | --- |
| The need is Azure Virtual Desktop or Remote Desktop Services, a default route arrives over ExpressRoute or VPN, peered networks span tenants, or Private Link access to Bastion is required. | Revisit the service choice with the workload owner before committing capacity. |

Estimate host hours, scale units and transfer against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/networking/bastion/README.md) through its [example](../../../infra/terraform/examples/bastion/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/bastion/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `tags`, `virtual_network_name`, `network_resource_group_name`, `scale_units` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm private reachability from the workstation, subnet size, permitted management traffic and a separately tested recovery route. | Networking service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Removing the old management route before testing guest sign-in can lock out operators.
Check private workstation access before the host owner removes any previous path.

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Administer a VM through a private Bastion host. The service owner checks the scope and operations checks the outcome.](../../diagrams/networking-bastion-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/networking-bastion-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm private reachability from the workstation, subnet size, permitted management traffic and a separately tested recovery route.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/bastion` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/networking/bastion` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Reserve AzureBastionSubnet and verify a separate working administrative path. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Confirm private reachability and supply the guest permissions separately.
6. Open a native client session to a test VM. Repeat with a user who lacks guest access and confirm the guest refuses the connection.

## Requirement inheritance

Apply the [resource standard](../../standards/bastion.md) at the stated level. The [operating procedure](../../runbooks/bastion-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| BAS-STD-001 | Inherited | [`BAS_STD_001_dedicated_subnet`](../../../infra/terraform/modules/networking/bastion/tests/baseline.tftest.hcl). Confirm the live result in check 001. |
| BAS-STD-002 | Inherited | [`BAS_STD_002_prefix_boundary`](../../../infra/terraform/modules/networking/bastion/tests/baseline.tftest.hcl). Confirm the live result in check 002. |
| BAS-STD-003 | Inherited | [Operator check 003](../../runbooks/bastion-operations.md) applies. Compare effective rules with current service requirements and exercise a fresh session. |
| BAS-STD-004 | Inherited | [Operator check 004](../../runbooks/bastion-operations.md) applies. Test Bastion access and confirm unauthorised direct SSH or RDP connections fail. |
| BAS-STD-005 | Inherited | [`BAS_STD_005_private_native`](../../../infra/terraform/modules/networking/bastion/tests/baseline.tftest.hcl). Confirm the live result in check 005. |
| BAS-STD-006 | Not applicable | The proposed host is new and private-only. |
| BAS-STD-007 | Inherited | [Operator check 007](../../runbooks/bastion-operations.md) applies. Review direct and inherited host, VM and guest roles and test denied access. |
| BAS-STD-008 | Inherited | [Operator check 008](../../runbooks/bastion-operations.md) applies. Inspect activation, expiry and inherited assignments. |
| BAS-STD-009 | Inherited | [Operator check 009](../../runbooks/bastion-operations.md) applies. Test selected client and target transport, certificate trust and permitted protocol. |
| BAS-STD-010 | Inherited | [Operator check 010](../../runbooks/bastion-operations.md) applies. Record feature support, regional zone options and session load tests. |
| BAS-STD-011 | Inherited | [Operator check 011](../../runbooks/bastion-operations.md) applies. Record a host outage exercise and evidence of restricted alternative or restored access. |
| BAS-STD-012 | Inherited | [Operator check 012](../../runbooks/bastion-operations.md) applies. Verify a session and host configuration change produce usable records. |
| BAS-STD-013 | Inherited | [Operator check 013](../../runbooks/bastion-operations.md) applies under the condition in the standard. Retrieve a recording using the exact client, authentication and storage configuration or record an approved alternative. |
| BAS-STD-014 | Inherited | [Operator check 014](../../runbooks/bastion-operations.md) applies. Record feature compatibility, regional support and migration conditions. |
| BAS-STD-015 | Not applicable | The proposed host is new and private-only. |
| BAS-STD-016 | Inherited | [Operator check 016](../../runbooks/bastion-operations.md) applies. Compare SKU, host hours, recording storage and shared failure domains. |

## Run it

If a tunnel opens but guest sign-in fails, check guest logs and the target rule. If it never opens, examine host state and workstation routing.
Use the [recovery procedure](../../runbooks/bastion-operations.md). Retain the independent administration route, restore the previous host or routing configuration and repeat both user tests. Never publish the guest to recover access.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/bastion-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
