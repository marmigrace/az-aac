---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# GitHub Container Registry standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision GitHub Container Registry.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GHCR-STD-003 | Must | Restrict build runner egress to approved registry and download routes. | An unrestricted runner can send private images to another service. | Verify the approved external service boundary and test an allowed pull and a denied destination. | None | For direct internet egress, record the GR-001 exception with safeguards, accountable approver and review date. | Our choice |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GHCR-STD-004 | Must | Check effective package access separately from visibility. | Inherited permissions may give unexpected teams publishing rights. | Inspect inherited access and direct grants, then verify read-only consumers cannot publish or delete. | None | Approved exception only | Our choice |
| GHCR-STD-005 | Must | Use the job token for publishing from authorised GitHub Actions workflows.<br>Applies when: The workflow has package access and supports the built-in token. | Long-lived personal credentials can outlive the job. | Inspect the workflow permissions and confirm only the release job can write packages. | `GITHUB_TOKEN`<br>Input `publishing_credential`<br>Our choice: Limit exposure to the authorised job. | Approved exception only | Our choice |
| GHCR-STD-006 | Must | Protect external client credentials in an approved secret store.<br>Applies when: A client outside GitHub Actions requires private access. | A leaked user token may expose several private packages. | Verify the classic personal access token has an owner, expiry and tested rotation. Limit pull-only clients to `read:packages` in the protected store. | None | Approved exception only | Our choice |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GHCR-STD-007 | Must | Require verified encrypted transport for registry operations. | An insecure registry override can expose credentials. | Check client configuration and verify an untrusted endpoint certificate stops the pull. | None | Approved exception only | Our choice |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GHCR-STD-008 | Must | Test build behaviour during a registry outage. | A fallback to an unverified image can compromise the build. | Block the registry in a rehearsal and verify the build stops or uses the approved digest from a trusted copy. | None | Approved exception only | Our choice |
| GHCR-STD-015 | Must | Test concurrent pulls under expected build demand. | Simultaneous cold starts can delay the entire build queue. | Run uncached pulls at [your: peak build concurrency] and check completion time against the target. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GHCR-STD-009 | Must | Rehearse recovery of critical package versions from an independent copy.<br>Applies when: Loss of the package would breach [your: recovery target]. | Package restoration depends on the original namespace remaining available. | Retrieve the retained image from a separate store and verify its digest before launching a test build. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GHCR-STD-010 | Must | Alert the package owner on repeated pull or publication failures. | A failed publication can leave consumers using an obsolete image. | Trace a failed test release from the workflow log to the named responder. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GHCR-STD-011 | Must | Scan every release digest for vulnerabilities before use. | A trusted account can still publish a vulnerable layer. | Compare the scan digest with the approved image and apply [your: vulnerability policy]. | None | Approved exception only | Our choice |
| GHCR-STD-012 | Must | Alert on unexpected changes to package visibility or publishing rights. | An access change can expose private packages. | Check a controlled permission change reaches the security owner with the actor and affected package. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GHCR-STD-001 | Must | Keep each package private unless the owner approves permanent public release. | A public package cannot return to private visibility. | Inspect actual package visibility and the dated release approval before a public change. | `private`<br>Input `package_visibility`<br>Our choice: Protect build material from anonymous access. | Approved exception only | Our choice |
| GHCR-STD-002 | Must | Limit registry use to development, build and tooling images. | Direct production pulls can bypass the approved Azure release process. | Trace Azure deployments to the approved Azure Container Registry digest or a recorded exception. | None | An architecture exception documents the runtime dependency, controls, owner and review date. | Our choice |
| GHCR-STD-013 | Must | Protect digests still referenced by active consumers from deletion. | Removing a referenced version can break reproducible builds. | Compare the proposed removal list with all active build manifests and confirm no overlap. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GHCR-STD-014 | Must | Pin each build input to an approved image digest. | A reused tag can silently replace trusted code. | Match the digest pulled in the build log to the signed or approved release record. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GHCR-STD-016 | Must | Assign an accountable cost owner to every package namespace. | Shared storage and runner costs can go unassigned. | Match each namespace to its owner, usage report and allocation method. | None | Approved exception only | Our choice |
| GHCR-STD-017 | Should | Review image storage and transfer volumes against current package terms. | Unused layers and repeated downloads can waste storage or runner time. | Compare retained image sizes and uncached downloads with the account terms and measured build costs. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| GHCR-STD-001 | You set it | Not checked | None | No GitHub Container Registry lifecycle check is recorded. | [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification) |
| GHCR-STD-002 | You set it | Not checked | None | No GitHub Container Registry lifecycle check is recorded. | [OE:02](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/formalize-operations-tasks) |
| GHCR-STD-003 | You set it | Not checked | None | No GitHub Container Registry network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| GHCR-STD-004 | You set it | Not checked | None | No GitHub Container Registry access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| GHCR-STD-005 | You set it | Not checked | None | No GitHub Container Registry access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| GHCR-STD-006 | You set it | Not checked | None | No GitHub Container Registry access test is recorded. | [SE:09](https://learn.microsoft.com/en-us/azure/well-architected/security/application-secrets) |
| GHCR-STD-007 | You set it | Not checked | None | No GitHub Container Registry encryption check is recorded. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| GHCR-STD-008 | You set it | Not checked | None | No GitHub Container Registry resilience test is recorded. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| GHCR-STD-009 | You set it | Not checked | None | No GitHub Container Registry recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| GHCR-STD-010 | You set it | Not checked | None | No GitHub Container Registry alert test is recorded. | [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| GHCR-STD-011 | You set it | Not checked | None | No GitHub Container Registry threat detection test is recorded. | [SE:02](https://learn.microsoft.com/en-us/azure/well-architected/security/secure-development-lifecycle) |
| GHCR-STD-012 | You set it | Not checked | None | No GitHub Container Registry threat detection test is recorded. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| GHCR-STD-013 | You set it | Not checked | None | No GitHub Container Registry lifecycle check is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| GHCR-STD-014 | You set it | Not checked | None | No GitHub Container Registry release check is recorded. | [OE:06](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/workload-supply-chain) |
| GHCR-STD-015 | You set it | Not checked | None | No GitHub Container Registry resilience test is recorded. | [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test) |
| GHCR-STD-016 | You set it | Not checked | None | No GitHub Container Registry cost check is recorded. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| GHCR-STD-017 | You set it | Not checked | None | No comparison of measured usage with service costs is recorded. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data), [CO:07](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-component-costs) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 3 |
| Security | 8 |
| Cost Optimization | 2 |
| Operational Excellence | 3 |
| Performance Efficiency | 1 |
