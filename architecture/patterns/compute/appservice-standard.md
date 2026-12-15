---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Serve a private Python web application

Guidance version 0.1, 13 December 2026. Proposed owner is the compute service owner. Azure tests have not run for this profile.

**A rollout can remove access to the deployment endpoint. Keep the previous package and a separate deployment route available.**

## Use this pattern?

Use a zone-redundant Linux Premium plan with a Python web app. Keep inbound private access separate from outbound virtual network integration.
[The service guide recommends threat protection for App Service](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/app-service-web-apps).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-compute.md) and the [reference architecture](../../reference-architectures/compute/azure-app-service-platform.md) to check fit.
The workload's runtime, network and operating needs fit App Service, including Web App for Containers.

| Outside this profile | Decision |
| --- | --- |
| The workload needs operating system control (assess virtual machines) or has Kubernetes requirements (assess AKS). | Revisit the service choice with the workload owner before committing capacity. |

Estimate plan instances, spare capacity and diagnostic volume against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/compute/app-service/README.md) through its [example](../../../infra/terraform/examples/app-service/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/app-service/variables.tf) defines types and constraints.
Supply `subscription_id`, `name`, `resource_group_name`, `location`, `plan_name`, `subnet_id`, `tags` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm inbound endpoint ownership, deployment endpoint resolution, delegated outbound subnet capacity and the signed application package. Exclude local durable state. | Compute service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

A rollout can remove access to the deployment endpoint. Keep the previous package and a separate deployment route available.
[Slots require separate private endpoints](https://learn.microsoft.com/en-us/azure/app-service/overview-private-endpoint).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Serve a private Python web application. The service owner checks the scope and operations checks the outcome.](../../diagrams/compute-appservice-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/compute-appservice-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm inbound endpoint ownership, deployment endpoint resolution, delegated outbound subnet capacity and the signed application package. Exclude local durable state.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/app-service` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/compute/app-service` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Confirm the delegated subnet and budget for all three plan workers. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Supply code, private access, DNS, grants and a disposable backend separately.
6. From a private client request a versioned health page and a backend read. Confirm the same request from a public client fails.

## Requirement inheritance

Apply the [resource standard](../../standards/app-service.md) at the stated level. The [operating procedure](../../runbooks/app-service-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| APP-STD-001 | Inherited | [Operator check 001](../../runbooks/app-service-operations.md) applies under the condition in the standard. Restart a test container and confirm files needed for recovery survive. |
| APP-STD-002 | Inherited | [Operator check 002](../../runbooks/app-service-operations.md) applies under the condition in the standard. Resolve the application and deployment hostnames from the approved networks and confirm they use that slot's private address. |
| APP-STD-003 | Inherited | [`APP_STD_003_private_origin`](../../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl). Confirm the live result in check 003. |
| APP-STD-004 | Inherited | [Operator check 004](../../runbooks/app-service-operations.md) applies. From the running app, confirm each required dependency resolves and connects through the agreed route. |
| APP-STD-005 | Inherited | [`APP_STD_005_disable_password_publishing`](../../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl). Confirm the live result in check 005. |
| APP-STD-006 | Inherited | [`APP_STD_006_per_app_identity`](../../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl). Confirm the live result in check 006. |
| APP-STD-007 | Inherited | [`APP_STD_007_tls`](../../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl). Confirm the live result in check 007. |
| APP-STD-008 | Inherited | [`APP_STD_008_https`](../../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl). Confirm the live result in check 008. |
| APP-STD-009 | Inherited | [`APP_STD_009_zonal_plan`](../../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl). Confirm the live result in check 009. |
| APP-STD-010 | Not applicable | The plan is dedicated to this app. |
| APP-STD-011 | Inherited | [Operator check 011](../../runbooks/app-service-operations.md) applies. Verify the rebuilt app can serve a test request with restored configuration and independently recovered data. |
| APP-STD-012 | Inherited | [Operator check 012](../../runbooks/app-service-operations.md) applies. Trace an induced dependency failure through application logs to the responder within [adopter input, alert window]. |
| APP-STD-013 | Inherited | [Operator check 013](../../runbooks/app-service-operations.md) applies under the condition in the standard. Confirm the plan covers the app and a sample alert reaches the security responder. |
| APP-STD-014 | Inherited | [Operator check 014](../../runbooks/app-service-operations.md) applies under the condition in the standard. Match the deployed runtime to the support schedule and check the owner has a dated upgrade plan. |
| APP-STD-015 | Inherited | [Operator check 015](../../runbooks/app-service-operations.md) applies. Redeploy the previous build in a test environment and confirm the expected version responds. |
| APP-STD-016 | Inherited | [`APP_STD_016_cost_tags`](../../../infra/terraform/modules/compute/app-service/tests/requirements.tftest.hcl). Confirm the live result in check 016. |
| APP-STD-017 | Inherited | [Operator check 017](../../runbooks/app-service-operations.md) applies. Compare allocated workers, peak demand and resilience headroom with the last capacity decision. |

## Run it

For a failed deployment test the deployment hostname separately from the application hostname. Correlate startup logs, health probes and outbound dependencies.
Use the [recovery procedure](../../runbooks/app-service-operations.md). Redeploy the previous signed package and configuration, then compare the version, backend access and request error rate before restoring traffic.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/appservice-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
