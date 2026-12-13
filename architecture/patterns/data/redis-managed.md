---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Rebuild a private Redis cache from its source

Guidance version 0.1, 13 December 2026. Proposed owner is the data service owner. Azure tests have not run for this profile.

**Cache replacement or flushing can overload the source. Limit concurrent refills and retain a bypass switch owned by the application.**

## Use this pattern?

Use an encrypted, highly available Balanced cache with cluster-aware clients, identity authentication and no key eviction. Keep the authoritative record elsewhere.
[Persistence alone cannot provide point-in-time recovery](https://learn.microsoft.com/en-us/azure/redis/how-to-persistence).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-databases.md) and the [reference architecture](../../reference-architectures/data/azure-managed-redis-platform.md) to check fit.
You have a new Redis need or must migrate from Azure Cache for Redis.

| Outside this profile | Decision |
| --- | --- |
| You need a system of record, or the source system already meets latency and load needs. | Revisit the service choice with the workload owner before committing capacity. |

Estimate cache capacity, replicas and source load during refill against expected and peak demand.

### What you supply

Use the [module](../../../infra/terraform/modules/data/managed-redis/README.md) through its [example](../../../infra/terraform/examples/managed-redis/README.md). Review the plan for the full resource list.
The [input contract](../../../infra/terraform/examples/managed-redis/variables.tf) defines types and constraints.
Supply `name`, `resource_group_name`, `location`, `tags`, `private_endpoint_subnet_id`, `private_dns_zone_id`, `subscription_id` through protected inputs.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Confirm client clustering support, private endpoint resolution, target data permissions and the fallback budget for a cold cache. | Data service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | An isolated Azure Storage state key, access log and recovery plan. | Operations |

### Decide before you create it

Cache replacement or flushing can overload the source. Limit concurrent refills and retain a bypass switch owned by the application.
[Microsoft recommends private endpoints for this service](https://learn.microsoft.com/en-us/azure/redis/private-link).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Rebuild a private Redis cache from its source. The service owner checks the scope and operations checks the outcome.](../../diagrams/data-redis-managed-logical.drawio.svg)

[Editable logical view](../../diagrams/data-redis-managed-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Confirm client clustering support, private endpoint resolution, target data permissions and the fallback budget for a cold cache.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Open `infra/terraform/examples/managed-redis` on the reviewed revision. Run `terraform init -backend=false -input=false -lockfile=readonly`, `terraform validate` and `terraform test` with the supplied mocks.
2. Repeat those offline checks in `infra/terraform/modules/data/managed-redis` without the lockfile flag. Stop on provider drift, an unexpected resource or a failed assertion.
3. Confirm the source of truth can take the full cache miss load during recovery. For an authorised test return to the example root in a clean checkout. Follow its private backend instructions. Set `INPUT_FILE` and `PLAN_FILE` to protected absolute paths outside the checkout.
4. Run `terraform plan -input=false -var-file="$INPUT_FILE" -out="$PLAN_FILE"`. Inspect `terraform show "$PLAN_FILE"` privately. Reject unapproved replacements, public paths and changes to shared resources.
5. Only the authorised operator may run `terraform apply "$PLAN_FILE"` after approval of that exact plan. Verify private DNS, data access and application refill logic independently.
6. Read a known record, invalidate its test key and refill it through the application. Deny a client without data access.

## Requirement inheritance

Apply the [resource standard](../../standards/managed-redis.md) at the stated level. The [operating procedure](../../runbooks/managed-redis-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| AMR-STD-001 | Inherited | [`AMR_STD_001_bind_private_path`](../../../infra/terraform/modules/data/managed-redis/tests/baseline.tftest.hcl). Confirm the live result in check 001. |
| AMR-STD-002 | Inherited | [`AMR_STD_002_deny_public_clients`](../../../infra/terraform/modules/data/managed-redis/tests/baseline.tftest.hcl). Confirm the live result in check 002. |
| AMR-STD-003 | Inherited | [Operator check 003](../../runbooks/managed-redis-operations.md) applies. Inspect data access assignments. |
| AMR-STD-004 | Inherited | [`AMR_STD_004_disable_keys`](../../../infra/terraform/modules/data/managed-redis/tests/baseline.tftest.hcl). Confirm the live result in check 004. |
| AMR-STD-005 | Inherited | [Operator check 005](../../runbooks/managed-redis-operations.md) applies under the condition in the standard. Run a client across token expiry. |
| AMR-STD-006 | Inherited | [`AMR_STD_006_encrypted_clients`](../../../infra/terraform/modules/data/managed-redis/tests/baseline.tftest.hcl). Confirm the live result in check 006. |
| AMR-STD-007 | Inherited | [`AMR_STD_007_redundant_cache`](../../../infra/terraform/modules/data/managed-redis/tests/baseline.tftest.hcl). Confirm the live result in check 007. |
| AMR-STD-008 | Inherited | [Operator check 008](../../runbooks/managed-redis-operations.md) applies under the condition in the standard. Simulate an empty cache. |
| AMR-STD-009 | Inherited | [Operator check 009](../../runbooks/managed-redis-operations.md) applies. Check a rebuild from authoritative data or a separate export against the agreed recovery targets. |
| AMR-STD-010 | Not applicable | Recovery uses the source system. This deployment joins no replication group. |
| AMR-STD-011 | Inherited | [Operator check 011](../../runbooks/managed-redis-operations.md) applies. Inject representative traffic. |
| AMR-STD-012 | Inherited | [Operator check 012](../../runbooks/managed-redis-operations.md) applies. Trace a test configuration change to a named responder. |
| AMR-STD-013 | Inherited | [Operator check 013](../../runbooks/managed-redis-operations.md) applies. Inspect the policy and expiry rules. |
| AMR-STD-014 | Not applicable | Recovery uses the source system. This deployment joins no replication group. |
| AMR-STD-015 | Inherited | [Operator check 015](../../runbooks/managed-redis-operations.md) applies. Replay the application commands against a test instance with the proposed policy. |
| AMR-STD-016 | Inherited | [Operator check 016](../../runbooks/managed-redis-operations.md) applies. Compare a peak-load sample and measured memory headroom with the proposed tier price. |
| AMR-STD-017 | Inherited | [`AMR_STD_017_require_cost_tags`](../../../infra/terraform/modules/data/managed-redis/tests/baseline.tftest.hcl). Confirm the live result in check 017. |

## Run it

When writes fail, compare memory use, key cardinality and client errors. Distinguish a full cache from a failed authentication attempt.
Use the [recovery procedure](../../runbooks/managed-redis-operations.md). Throttle refills, switch reads to the authoritative store within agreed limits and rebuild hot keys gradually. Compare sample values before resuming normal traffic.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/redis-managed.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
