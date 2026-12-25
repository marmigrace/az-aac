# Start here

Start with the design question you need to answer.

- **Can the network design work with our inputs?** [Run the offline example](README.md#usage). Compare a complete hub-spoke design with one that still needs a decision.
- **How do we know a deployed setting matches the design?** [Follow the Event Hubs requirement](README.md#follow-one-requirement-through-the-chain) through Terraform and a recorded drift test.
- **How much exists for another service?** [Check coverage](COVERAGE.md) before choosing a pattern or module.

## The layers

| Layer | Answers | Use it when |
| --- | --- | --- |
| [Resource standard](architecture/standards/README.md) | What must this resource have? | You are provisioning it |
| [Reference architecture](architecture/reference-architectures/README.md) | How does this platform work? | You are designing |
| [Pattern](architecture/pattern-catalogue.md) | Which exact configuration do I build? | You have chosen the service |
| Terraform (`infra/terraform/`) | How is the pattern built? | You are deploying |
| [Guardrail](architecture/standards/all-resources/coverage.yaml) | Which musts are checked automatically? | You are checking a plan or deployment |
| [Decision record (ADR)](architecture/standards/decisions/README.md) | Why was a debatable choice made? | You want to question or change it |

## How standards and patterns fit together

**Standard (the minimum) + design choices = pattern.**

- A resource has one standard. It can have several patterns.
- Every pattern accounts for every line of its **main resource's** standard.
- Patterns differ in their choices, such as tier, size, zones and when to use
  them. The reference architecture holds the facts behind those choices.
- A pattern may be stricter than the standard, never looser.
- Other resources in the pattern are supporting. The pattern links their
  standards and does not list them line by line. Those standards still apply
  when you provision them.

For example, one PostgreSQL standard could serve three patterns:

```text
PostgreSQL standard (the same lines for all)
 ├── Zone-redundant production
 ├── Low-cost non-production
 └── Read replica in a second region
```

These three show the idea. The
[pattern catalogue](architecture/pattern-catalogue.md) lists the real ones.

A pattern records each line of the standard once:

| The pattern says | Meaning |
| --- | --- |
| Inherited | The pattern carries the line. This does not prove it is met. |
| Not applicable | The line does not apply. The pattern gives the reason. |
| Excepted | The exception is recorded and your organisation approves it. |
| Not followed | Only for a `should`. The pattern says why. |

A low-cost pattern can use an exception the standard allows, such as for
non-production. It cannot silently drop a line.

`scripts/check_pattern_standards.py` finds a missing line, and a line added or
reworded since the pattern was last reviewed. It cannot tell that "Inherited" is
true, and it lists the patterns it does not check yet.
Guardrails check only some musts.

To build something:

1. Pick a pattern from the [pattern catalogue](architecture/pattern-catalogue.md).
   It is the menu. Every mapped resource has a written pattern, though not every
   pattern has Terraform yet.
2. Check it against each resource's
   [standard](architecture/standards/README.md).

## Find what you need

| I want to | Go to |
| --- | --- |
| See what exists for each resource | [Resource coverage](COVERAGE.md) |
| Choose an Azure service | [Selection guides](architecture/tech-select-guide/README.md) |
| Compare with Microsoft's recommendations | [Resource standards](architecture/standards/README.md), under **Also advised by Microsoft** |
| Trace a requirement | [Resource standards](architecture/standards/README.md) |
| See how far a composed capability is proven | [Releases](architecture/releases/README.md) |
| Turn my organisation's values into checked Terraform inputs | [Architecture models](architecture/models/README.md) and the [overlay](overlay/README.md) |
| Operate a service | [Runbooks](architecture/runbooks/README.md) |
| Name a resource | [Naming convention](architecture/naming-convention.md) |
| Contribute | [Contributing](CONTRIBUTING.md) |

## Adopting this in your organisation

Everything here is **recommended**, not approved for you. Record your region,
naming, tag values, address plan, recovery targets and decisions in your own
[overlay](overlay/README.md). This repository holds no organisation's rules.
For the hub-spoke foundation, `scripts/check_overlay.py` checks the overlay
offline and writes proposed Terraform inputs.

### How a service matures

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/diagrams/how-a-service-matures-dark.drawio.svg">
  <img src="./docs/diagrams/how-a-service-matures-light.drawio.svg" width="100%" alt="Planned means listed. Guidance has a written design. Buildable adds Terraform and controls. Verified requires dated evidence from Azure, limited to the scope tested.">
</picture>

*Verified applies to the recorded test. Check its date, configuration and scope before relying on it.*

Each document states a maturity:

| Maturity | Meaning |
| --- | --- |
| Planned | On the pattern catalogue. The pattern is not written yet |
| Guidance | Written from Microsoft guidance. `sources_checked` gives the date |
| Buildable | Terraform and automated controls exist |
| Verified | Tested in Azure, with date and evidence |

Read the [coverage register](COVERAGE.md) alongside the document. A resource can have an Azure test for one configuration while other requirements remain unchecked. Open the linked test record to see the scope and date. `sources_checked` records a source review date, not a test or approval.

One resource is done when all of these exist:

- A reference architecture, a standard and a pattern.
- A module with tests named per requirement.
- Policy checks.
- A runbook.
- One real Azure run that passed the as-built check, the drift check and
  teardown.
- A cost figure for the SKUs the test uses.
