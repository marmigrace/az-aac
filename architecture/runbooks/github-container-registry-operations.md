---
type: runbook
maturity: guidance
sources_checked: null
review_by: 2027-03-13
---

# Publish a private tooling image to GitHub Packages

The containers service owner coordinates this procedure with the consumer. Azure rehearsal remains outstanding.
Read the [pattern](../patterns/containers/ghcr-standard.md) and [standard](../standards/github-container-registry.md) before changing the service.

## Irreversible actions

**Making a package public can expose every layer. Record the original digest and preserve a verified recovery copy before cleanup.** The service owner approves changes to retained data or access separately.

## Roles

| Role | Responsibility | Decision |
| --- | --- | --- |
| Containers service owner | Compare the live configuration with the last reviewed revision | Stop the change or restore service |
| Build workflow representative | Reproduce the fault with a safe test case | Confirm the consumer outcome |
| Duty engineer | Preserve the timeline and correlate both sides | Escalate a missed recovery target |

## Prerequisites

Review repository inheritance, workflow permissions and package visibility. Keep the approved runtime registry separate.
Record the recovery deadline, permitted data loss and named escalation contact. Confirm read access to the change record and consumer evidence.

## Signals

| Symptom | Evidence to compare | Response |
| --- | --- | --- |
| The expected operation fails | Time of the last successful test, consumer error and service health | [Isolate the failure](#isolate-the-failure) |
| The latest change differs from the approved revision | Change history and the configuration export | [Rollback](#rollback) |

## Isolate the failure

1. Pause additional changes. Capture the failing test identifier and UTC time without including customer data.
2. For a failed pull check package visibility, repository linkage and job permissions. Compare the requested digest with the approved manifest.
3. Publish a synthetic image, compare the returned digest with the build record and test a pull from both allowed and unlisted repositories.
4. Stop if the test exceeds the approved scope. Escalate unexpected access to the security owner and preserve the evidence privately.

## Rollback

1. Withdraw access to a suspect version and select a verified earlier digest. If the namespace cannot be restored, rebuild from trusted source into a new private package.
2. Repeat the consumer test. If the observed result still differs, keep the change paused and escalate before the recovery deadline.
3. Confirm package storage, retained layers and transfer with the cost owner before releasing temporary capacity.

## Acceptance checks

Use the conditions in the standard. Record a result or a reason for exclusion on every applicable change.
A mock plan cannot establish any of these operational outcomes.

| Check | Applies when | What the operator verifies |
| --- | --- | --- |
| GHCR-STD-001 | Always | Inspect actual package visibility and the dated release approval before a public change. |
| GHCR-STD-002 | Always | Trace Azure deployments to the approved Azure Container Registry digest or a recorded exception. |
| GHCR-STD-003 | Always | Verify the approved external service boundary and test an allowed pull and a denied destination. |
| GHCR-STD-004 | Always | Inspect inherited access and direct grants, then verify read-only consumers cannot publish or delete. |
| GHCR-STD-005 | The workflow has package access and supports the built-in token. | Inspect the workflow permissions and confirm only the release job can write packages. |
| GHCR-STD-006 | A client outside GitHub Actions requires private access. | Verify the classic personal access token has an owner, expiry and tested rotation. Limit pull-only clients to `read:packages` in the protected store. |
| GHCR-STD-007 | Always | Check client configuration and verify an untrusted endpoint certificate stops the pull. |
| GHCR-STD-008 | Always | Block the registry in a rehearsal and verify the build stops or uses the approved digest from a trusted copy. |
| GHCR-STD-009 | Loss of the package would breach [adopter input, recovery target]. | Retrieve the retained image from a separate store and verify its digest before launching a test build. |
| GHCR-STD-010 | Always | Trace a failed test release from the workflow log to the named responder. |
| GHCR-STD-011 | Always | Compare the scan digest with the approved image and apply [adopter input, vulnerability policy]. |
| GHCR-STD-012 | Always | Check a controlled permission change reaches the security owner with the actor and affected package. |
| GHCR-STD-013 | Always | Compare the proposed removal list with all active build manifests and confirm no overlap. |
| GHCR-STD-014 | Always | Match the digest pulled in the build log to the signed or approved release record. |
| GHCR-STD-015 | Always | Run uncached pulls at [adopter input, peak build concurrency] and check completion time against the target. |
| GHCR-STD-016 | Always | Match each namespace to its owner, usage report and allocation method. |
| GHCR-STD-017 | Always | Compare retained image sizes and uncached downloads with the account terms and measured build costs. |

## Not covered

Changes to shared permissions, destructive recovery and redesign require separate authority. The service owner coordinates them with affected consumers.

## Evidence to keep

Keep the approved revision, original and restored settings, time to recover, unresolved loss and the consumer decision in the private change record.
[A public package cannot return to private visibility](https://docs.github.com/en/packages/learn-github-packages/configuring-a-packages-access-control-and-visibility).
