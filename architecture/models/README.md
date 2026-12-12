# Architecture models

An architecture model says which networks and services a platform capability
has, how they connect, which trust boundary each sits in and which requirement
IDs it assigns to each. Every must in the linked standards is assigned or
listed under `out_of_scope` with a reason. It links to the standard, pattern
and Terraform root. It does not copy their text.

`scripts/check_overlay.py` combines a model with your
[organisation overlay](../../overlay/README.md). It returns VALID, BLOCKED or
FAIL. When VALID, it writes an effective design and proposed Terraform inputs.
It never deploys anything.

| Model | Capability | Terraform root | Status |
| --- | --- | --- | --- |
| [hub-spoke-foundation](hub-spoke-foundation.yaml) | Hub-spoke platform | `infra/terraform/environments/reference-landing-zone` | Offline pilot. Synthetic overlay only. |

Why YAML and not CALM is in the repository decision
[Architecture model format](../../docs/adr/0001-architecture-model-format.md).

## How it works

```mermaid
flowchart TB
  accTitle: From model and overlay to proposed Terraform inputs
  accDescr: The model links to existing standards. The overlay supplies organisation values. check_overlay.py blocks on missing values, fails on contradictions and otherwise writes generated files. A person then plans with the existing Terraform root and checks.
  S["Resource standards, guardrail coverage, ADRs"] --> M["Architecture model"]
  O["Organisation overlay"] --> C{"check_overlay.py"}
  M --> C
  C -->|"missing value, pending decision"| B["BLOCKED: nothing written"]
  C -->|"unknown ID, contradiction, expired exception"| F["FAIL: nothing written"]
  C -->|VALID| G["generated/: effective design, tfvars, policy manifest, CALM, evidence page"]
  G -.->|"a person runs it"| P["terraform plan with existing tests and policy checks"]
```

The dotted step is manual. No workflow runs it. Issue #38 owns a deploy
pipeline.

## Try it offline

You need Python 3 and `pip install -r scripts/requirements.txt`. No Azure
account is used.

1. Run `python3 scripts/check_overlay.py overlay/synthetic`. It prints
   `overlay overlay/synthetic: VALID` and exits 0.
2. Run `python3 scripts/check_overlay.py overlay/example`. It prints one
   `BLOCKED:` line for each missing value and exits 2.
3. Read [the synthetic evidence page](../../overlay/synthetic/generated/evidence.md).
   It shows each requirement, what checks it and whether an exception applies.

## Adopt it

For an architect:

1. Read the model and the [hub-spoke standard](../standards/hub-spoke-platform.md).
2. In a private fork, copy `overlay/example` to `overlay/<your-name>`.
3. Record your decision on
   [ADR-0001 hub-spoke and Private Link networking](../standards/decisions/0001-hub-spoke-private-link-networking.md),
   your exceptions and your owner roles.
4. Run the check. Work through each `BLOCKED:` line until none remain.

For a platform engineer:

1. Fill in the region, tags, address plan and flow matrix in your overlay.
2. Run `python3 scripts/check_overlay.py overlay/<your-name> --write`.
3. Review `generated/terraform.tfvars.json`. Add `subscription_id` at run time.
   Never commit it.
4. From the Terraform root, run `terraform plan -var-file=<path to the tfvars>`
   and the guardrail checks in [CLAUDE.md](../../CLAUDE.md). The plan is yours
   to review and apply.

## What it checks and what it does not

| Checked before any plan | Not checked |
| --- | --- |
| Every requirement and ADR ID exists | That an approval or evidence link is genuine |
| Every must in the linked standards is assigned or listed as out of scope | That the out-of-scope reasons are right |
| The overlay holds no GUID or `/subscriptions/` path | Secrets in free text that look like neither |
| Required values are present. TBD blocks and is never defaulted. | Anything in Azure, or that a deployment matches |
| Address ranges do not overlap (HUB-STD-001) | Network security group rules, routes or reachability |
| Tag values come from your catalogue (GR-003) | Requirements with no design check, policy control or test |
| Spoke-to-spoke flows need a hub appliance (HUB-STD-003) | Other Terraform roots or capabilities |
| Every exception is approved, in date and compensated when it relaxes a must | Whether an exception is a good idea |
| A weakening setting has an active exception (HUB-STD-007) | |
| The Terraform root can build each node and relationship | That the standard's own review date has passed (shown, not enforced) |

An exception expires on its `review_by` date. After that date the check fails
until someone renews or removes it. Most exceptions are recorded only: the
generated inputs change only when an exception allows a setting, such as
forwarded traffic. The evidence page says which.

`scripts/check.py` checks the synthetic overlay with a fixed date, so an
expiry never fails an unrelated pull request. The tests prove expiry.

## Where each generated field comes from

| Field | Source |
| --- | --- |
| Requirement text, level, proven by | `architecture/standards/*.yaml` |
| Guardrail checks, gaps, controls | `architecture/standards/all-resources/coverage.yaml` |
| Azure proof | `architecture/resource-coverage.yaml` row for the capability |
| Values, owners, decisions, exceptions | The overlay |
| `valid_until` | Earliest of the standard's `review_by` and each applied exception's `review_by` |

## Existing tools considered

Checked on 2026-12-12. "Reuse" means the repository already uses it.

| Tool | Licence | Decision | Why |
| --- | --- | --- | --- |
| Azure Verified Modules | MIT | Reuse | The VNet module wraps `avm-res-network-virtualnetwork` 0.23.0. The model adds no module. |
| Azure Landing Zones and `avm-ptn-alz` | MIT | Not for this slice | They model management groups and policy archetypes. This model covers workload network topology. A later model could reference them. |
| Enterprise Policy as Code | MIT | Integrate later | Its exemption files have `expiresOn` and scopes. The policy manifest lists `exemptions_needed` that map to them. Writing EPAC files needs real scopes, which this repository never holds. |
| FINOS CALM | Apache-2.0 | Export only | See decision 0001. |
| OPA | Apache-2.0 | Reuse | Plan-time controls in `infra/policy-as-code/opa` are listed per requirement. |
| Conftest | Apache-2.0 | Reject for now | It wraps OPA. The repository already runs `opa test` and `opa eval` directly. |
| Checkov | Apache-2.0 | Reuse | Custom checks are listed per guardrail. |
| OpenTelemetry | Apache-2.0 | Not evaluated | This slice has no runtime telemetry. |

## Next steps

- The [Azure Foundation release](../releases/README.md) uses this effective
  design as its input (issue #144).
- Issue #81: compare `valid_until` and the Azure proof date with later changes.
- Issue #79: compare a deployed hub and spokes with the effective design.
- Issue #38: plan from the generated inputs in a pipeline, with owner approval.
