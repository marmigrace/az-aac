# Start here

Pick the line that matches what you want to do.

| I want to | Go to |
| --- | --- |
| See what exists for each resource | [Resource coverage](COVERAGE.md) |
| Choose an Azure service | [Selection guides](architecture/tech-select-guide/README.md) |
| Understand a platform design | [Reference architectures](architecture/reference-architectures/README.md) |
| Reuse a buildable component | [Patterns](architecture/patterns/README.md) |
| See why a choice was made | [Decisions](architecture/adrs/README.md) |
| Trace a requirement | [Requirement registers](architecture/requirements/README.md) |
| See what is enforced | [Guardrail coverage](architecture/guardrails/coverage.yaml) |
| Operate a service | [Runbooks](architecture/runbooks/README.md) |
| Name a resource | [Naming convention](architecture/naming-convention.md) |
| Contribute | [Contributing](CONTRIBUTING.md) |

## What Microsoft recommends and what we do

See the [recommendation tables](architecture/recommendations/README.md).

## Adopting this in your organisation

Everything here is **recommended**, not approved for you. Record your region,
naming, tag values, address plan, recovery targets and decisions on your side.
This repository holds no organisation's rules.

Each document states a maturity:

| Maturity | Meaning |
| --- | --- |
| Guidance | Written from Microsoft guidance; `sources_checked` gives the date |
| Buildable | Terraform and automated controls exist |
| Verified | Tested in Azure, with date and evidence |

How far each area goes:

- Azure Container Registry and Virtual Network have requirement registers,
  Terraform and some automated checks. Neither is verified end to end.
- Other domains are mostly Guidance reference architectures.
- `sources_checked` shows when cited sources were read. It is not approval or
  testing.
