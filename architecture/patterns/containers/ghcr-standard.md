---
type: pattern
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Publish a private tooling image to GitHub Packages

Guidance version 0.1, 13 December 2026. Proposed owner is the containers service owner. Azure tests have not run for this profile.

**Making a package public can expose every layer. Record the original digest and preserve a verified recovery copy before cleanup.**

## Use this pattern?

Use one private package linked to a publishing repository. Permit a named workflow to publish and a separate client to pull by digest.
[A public package cannot return to private visibility](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility).

Use the [selection guide](../../tech-select-guide/technology-selection-guide-container-registry.md) and the [reference architecture](../../reference-architectures/containers/github-container-registry-platform.md) to check fit.
Evaluating a registry for suitable consumers, after comparing deployment target, identity, network, provenance and pull demand.

| Outside this profile | Decision |
| --- | --- |
| Azure runtimes need to pull private images. prefer Azure Container Registry, as a long-lived token would likely be needed. | Revisit the service choice with the workload owner before committing capacity. |

Estimate package storage, retained layers and transfer against expected and peak demand.

### What you supply

This is an operating design. The accountable owner controls the change through the existing service administration process. It creates no standalone Terraform deployment.

| Input | What to give | From |
| --- | --- | --- |
| Scope | Review repository inheritance, workflow permissions and package visibility. Keep the approved runtime registry separate. | Containers service owner |
| Operator | A named identity limited to the reviewed change. Confirm the exact permissions in the target scope. | Access owner |
| Change record | The versioned export, proposed difference and original owner. | Operations |

### Decide before you create it

Making a package public can expose every layer. Record the original digest and preserve a verified recovery copy before cleanup.
[GitHub Actions can publish with its job token](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry).

## Logical diagram

The diagram shows the selected service boundary and the decisions that remain with the caller and operator.

![Publish a private tooling image to GitHub Packages. The service owner checks the scope and operations checks the outcome.](../../diagrams/containers-ghcr-standard-logical.drawio.svg)

[Editable logical view](../../diagrams/containers-ghcr-standard-logical.drawio). The blue box marks the design boundary. External teams own the connections and verify the end result.

## Assumptions, dependencies and constraints

Review repository inheritance, workflow permissions and package visibility. Keep the approved runtime registry separate.
Record capacity, recovery and time limits in the change request. Review supporting [resource standards](../../standards/README.md) with each dependency owner.

## Build it

1. Review repository inheritance, workflow permissions and package visibility. Keep the approved runtime registry separate.
2. Export the current scope and submit the proposed difference to the owner. Stop if any unrelated consumer or privileged access would change.
3. Use one private package linked to a publishing repository. Permit a named workflow to publish and a separate client to pull by digest.
4. Publish a synthetic image, compare the returned digest with the build record and test a pull from both allowed and unlisted repositories.

## Requirement inheritance

Apply the [resource standard](../../standards/github-container-registry.md) at the stated level. The [operating procedure](../../runbooks/github-container-registry-operations.md) lists the checks.
Inherited requirements still need evidence. A named test checks only the represented setting.

| ID | Disposition | How to check it |
| --- | --- | --- |
| GHCR-STD-001 | Inherited | [Operator check 001](../../runbooks/github-container-registry-operations.md) applies. Inspect actual package visibility and the dated release approval before a public change. |
| GHCR-STD-002 | Inherited | [Operator check 002](../../runbooks/github-container-registry-operations.md) applies. Trace Azure deployments to the approved Azure Container Registry digest or a recorded exception. |
| GHCR-STD-003 | Inherited | [Operator check 003](../../runbooks/github-container-registry-operations.md) applies. Verify the approved external service boundary and test an allowed pull and a denied destination. |
| GHCR-STD-004 | Inherited | [Operator check 004](../../runbooks/github-container-registry-operations.md) applies. Inspect inherited access and direct grants, then verify read-only consumers cannot publish or delete. |
| GHCR-STD-005 | Inherited | [Operator check 005](../../runbooks/github-container-registry-operations.md) applies under the condition in the standard. Inspect the workflow permissions and confirm only the release job can write packages. |
| GHCR-STD-006 | Inherited | [Operator check 006](../../runbooks/github-container-registry-operations.md) applies under the condition in the standard. Verify the classic personal access token has an owner, expiry and tested rotation. |
| GHCR-STD-007 | Inherited | [Operator check 007](../../runbooks/github-container-registry-operations.md) applies. Check client configuration and verify an untrusted endpoint certificate stops the pull. |
| GHCR-STD-008 | Inherited | [Operator check 008](../../runbooks/github-container-registry-operations.md) applies. Block the registry in a rehearsal and verify the build stops or uses the approved digest from a trusted copy. |
| GHCR-STD-009 | Inherited | [Operator check 009](../../runbooks/github-container-registry-operations.md) applies under the condition in the standard. Retrieve the retained image from a separate store and verify its digest before launching a test build. |
| GHCR-STD-010 | Inherited | [Operator check 010](../../runbooks/github-container-registry-operations.md) applies. Trace a failed test release from the workflow log to the named responder. |
| GHCR-STD-011 | Inherited | [Operator check 011](../../runbooks/github-container-registry-operations.md) applies. Compare the scan digest with the approved image and apply [adopter input, vulnerability policy]. |
| GHCR-STD-012 | Inherited | [Operator check 012](../../runbooks/github-container-registry-operations.md) applies. Check a controlled permission change reaches the security owner with the actor and affected package. |
| GHCR-STD-013 | Inherited | [Operator check 013](../../runbooks/github-container-registry-operations.md) applies. Compare the proposed removal list with all active build manifests and confirm no overlap. |
| GHCR-STD-014 | Inherited | [Operator check 014](../../runbooks/github-container-registry-operations.md) applies. Match the digest pulled in the build log to the signed or approved release record. |
| GHCR-STD-015 | Inherited | [Operator check 015](../../runbooks/github-container-registry-operations.md) applies. Run uncached pulls at [adopter input, peak build concurrency] and check completion time against the target. |
| GHCR-STD-016 | Inherited | [Operator check 016](../../runbooks/github-container-registry-operations.md) applies. Match each namespace to its owner, usage report and allocation method. |
| GHCR-STD-017 | Inherited | [Operator check 017](../../runbooks/github-container-registry-operations.md) applies. Compare retained image sizes and uncached downloads with the account terms and measured build costs. |

## Run it

For a failed pull check package visibility, repository linkage and job permissions. Compare the requested digest with the approved manifest.
Use the [recovery procedure](../../runbooks/github-container-registry-operations.md). Withdraw access to a suspect version and select a verified earlier digest. If the namespace cannot be restored, rebuild from trusted source into a new private package.
Compare elapsed time with the agreed recovery target before returning service.

## Gaps and limits

Review the [guardrail register](../../standards/all-resources/coverage.yaml) for network access, encryption and tags.
No new policy enforcement is claimed. Verify allowed and refused access, alert receipt, peak behaviour and recovery independently.

## Sources

The [evidence record](../../../sources/claims/ghcr-standard.yaml) covers selected product statements. The design choices and test procedures are repository guidance.
