# Requirement registers

Each register traces proposed requirements for one slice through the delivery
chain. No requirement here is approved.

| Register | Sample design | Runbook |
| --- | --- | --- |
| [ACR](acr.yaml) | [ACR sample](../workload-designs/acr-sample.md) | [ACR](../runbooks/acr.md) |
| [Virtual Network](vnet.yaml) | [VNet sample](../workload-designs/virtual-network-sample.md) | [Virtual Network](../runbooks/virtual-network.md) |

## The chain

`selection_guide`, `adr`, `reference_architecture`, `pattern`, `terraform`,
`guardrail`, `validation`, `runbook`.

`source` names the repository file and section the requirement came from.
Identifiers are stable. `ACR-REQ-001` to `007` keep the subjects used in the
[ACR platform reference architecture](../reference-architectures/containers/azure-container-registry-platform.md);
`008` to `011` separate out parts that can be checked, or not, on their own.

## How to read a stage

- A **list** names repository files that address the requirement, wholly or in
  part. It does not mean the requirement is met.
- A **gap** says why nothing addresses that stage yet.
- A `validation` entry is a test or policy file that checks configuration. It
  does not mean the test passed, the policy is assigned or anything was tested
  in Azure.
- A `runbook` entry points to a draft, untested procedure.
- An ADR entry can be a proposed decision; check the ADR status.

Check registers with `python scripts/validate_requirements.py`. It checks the
schema and that linked files exist, not whether a link is accurate.
