---
type: runbook
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Azure Container Apps operations and recovery

## Scope

Use this for the [private HTTP service](../patterns/containers/containerapps-standard.md).
The Terraform root manages the environment, app, endpoint, zone group and log export.
The image authenticates requests. The platform team runs the checks with the
workload and network owners. **All Azure steps are untested. Azure tests are NOT RUN.**

## Data loss and one-way choices

The [service has no built-in backup of app data](https://learn.microsoft.com/en-us/azure/reliability/reliability-container-apps).
Local files disappear on shutdown. Stop if the image writes durable data there.
The workload owner approves disposal and validates any external recovery.
The platform and network owners approve a new environment for changes to network
type, accessibility, subnet size or zone choice. Never recreate a live environment
as the first response to a failed revision.

## Roles

| Role | Does | Approves |
| --- | --- | --- |
| Platform operator | Checks health, capacity, configuration and revisions | Environment recovery |
| Release and workload owners | Maintain the image, allowed principals, probes and test requests | Image promotion, rollback and business recovery |
| Network and registry owners | Prove resolution, routes, endpoint and pull access | Changes to shared dependencies |
| Security and operations | Review privileges, log access, Defender and alert delivery | Access lists, response thresholds and escalation |

## Prerequisites

1. Retrieve the approved configuration, previous image digest, suffix history and protected state reference. Match `environment_id`, `app_id`, `app_fqdn` and `private_endpoint_id` to the incident.
2. Confirm two test paths, a connected client and an approved outside client. Prepare named allowed and disallowed test principals and a harmless application request.
3. Check read access to app revisions, the endpoint, Azure Monitor, Service Health and the workspace. Confirm the release operator can deploy through the reviewed root.
4. Confirm recovery targets, budget, response thresholds and the escalation contact. If any are absent, escalate before changing resources.

## Requirement checks

These checks come from the [Container Apps standard](../standards/container-apps.md). None has been run in Azure.
Record each result, or why the check does not apply.

| Check | Applies when | What to check, and who does it |
| --- | --- | --- |
| CONTAINERAPPS-STD-017 | Always | Platform owner: no production app shares an environment with a non-production app. |
| CONTAINERAPPS-STD-018 | A plan changes a fixed environment setting | Release owner: the plan replaces nothing, or a migration plan covers it. |
| CONTAINERAPPS-STD-021 | TCP ingress or extra ports | Workload owner: the app terminates TLS, and the review record names the port. |
| CONTAINERAPPS-STD-023 | Pulls use a managed identity | Registry owner: `az acr config authentication-as-arm show -r <registry>` reports `enabled`. |
| CONTAINERAPPS-STD-024 | CONTAINERAPPS-STD-023 applies | Registry owner: a dated exception names the registry, consumer and owner. |
| CONTAINERAPPS-STD-025 | The app reaches Entra-protected resources | Identity owner: it uses a managed identity with the narrowest role, with no key or password. |
| CONTAINERAPPS-STD-026 | Always | Security: only principals on the secret owner's list can list secrets or start jobs. |
| CONTAINERAPPS-STD-028 | Always | Workload owner: sampled console logs hold no secret, token or personal data. |
| CONTAINERAPPS-STD-029 | Always | Operations: a `Replicas` or `RestartCount` alert notifies an action group. |
| CONTAINERAPPS-STD-030 | Always | Operations: `UsageNanoCores` and `WorkingSetBytes` alerts notify an action group. |
| CONTAINERAPPS-STD-031 | Always | Operations: a Service Health alert covers Container Apps in the region. |
| CONTAINERAPPS-STD-032 | Ingress is disabled | Workload owner: the app has a minimum replica or a custom scale rule. |
| CONTAINERAPPS-STD-035 | Always | Security: Registry access is on in Defender CSPM. |
| CONTAINERAPPS-STD-036 | Ingress is enabled | Workload owner: only a named list of callers reaches the app. |
| CONTAINERAPPS-STD-037 | TCP ingress or extra ports | Workload owner: each port's handler checks the caller's identity. |
| CONTAINERAPPS-STD-038 | Always | Network owner: the subnet is dedicated, delegated to `Microsoft.App/environments` and /27 or larger. |
| CONTAINERAPPS-STD-039 | Outbound filtering is needed | Network owner: the subnet route table sends traffic to a controlled egress point. |
| CONTAINERAPPS-STD-040 | The environment is internal | Network owner: network security group rules limit inbound traffic and allow the required platform traffic. |
| CONTAINERAPPS-STD-041 | Always | Platform operator: a dated review inside your interval shows the environment is not idle, failed or blocked. |
| CONTAINERAPPS-STD-042 | Always | Platform owner: a pipeline run rebuilt the service in a second region, with the date recorded. |
| CONTAINERAPPS-STD-043 | The app holds data it cannot recreate | Workload owner: it is in an external store or zone-redundant file share. |
| CONTAINERAPPS-STD-044 | Always | Platform operator: a dated rebuild rehearsal inside your interval records its result. |
| CONTAINERAPPS-STD-045 | Always | Platform owner: a budget with alerts covers the environment resource group and its managed resource group. |
| CONTAINERAPPS-STD-046 | Always | Platform owner: the environment and apps are defined in source control, and a pipeline run applied them. |
| CONTAINERAPPS-STD-048 | Before release | Workload owner: a dated test removes replicas, fails a health endpoint and records the removal time. |
| CONTAINERAPPS-STD-049 | A private endpoint or internal environment | Network owner: the private DNS zone is linked to every network that connects. |

## Signals

Use the [metric and log sources](../patterns/containers/containerapps-standard.md#run-it).
For CONTAINERAPPS-STD-009, CONTAINERAPPS-STD-029, CONTAINERAPPS-STD-030 and CONTAINERAPPS-STD-031, operations routes each signal to an action group with a named responder.
Send a test alert and verify delivery. Agree thresholds and evaluation windows per workload.

| Symptom | Signal and where to see it | Go to |
| --- | --- | --- |
| Private requests fail or a caller gets unintended access | Azure Monitor `Requests` by 401, 403 and 5xx, unusual volume or missing requests | [Access](#check-client-access) |
| Release stalls or performance falls | Revision status, `Replicas`, `RestartCount`, `UsageNanoCores`, `WorkingSetBytes`, latency and system logs | [Revision](#diagnose-a-failed-revision) |
| Resource changes, outage or missing logs | Activity log, Azure Service Health, environment status, latest console and system events | [Operations](#verify-operations-and-rebuild) |

## Check client access

Use at handover, after every network change and when requests fail.

1. Check CONTAINERAPPS-STD-001, CONTAINERAPPS-STD-002, CONTAINERAPPS-STD-015, CONTAINERAPPS-STD-016, CONTAINERAPPS-STD-019 and CONTAINERAPPS-STD-038. Confirm the correct stage, zone redundancy, workload profiles and dedicated delegated subnet. Verify public access is disabled, then confirm the endpoint connection is approved.
2. Run `nslookup "$APP_FQDN"` on each permitted network. Compare the answer to the endpoint interface. On mismatch, check the regional zone group, client links and forwarding with the network owner.
3. Test CONTAINERAPPS-STD-003 and CONTAINERAPPS-STD-020. Inspect `peerAuthentication.mtls.enabled` and `peerTrafficConfiguration.encryption.enabled` on the environment. Require both true. Confirm HTTPS with certificate validation works and HTTP returns no app content. Reject an exposed health port.
4. Test CONTAINERAPPS-STD-013 and CONTAINERAPPS-STD-036. Expect an authorised response over HTTPS, 401 without a valid token and 403 for a valid but unlisted principal. Expect no application response from outside. If any forbidden call works, stop release and isolate callers through the incident owner.
5. Test outbound paths from the approved environment. Confirm private registry login and data paths, identity and monitoring work. Confirm an unrelated destination is denied where filtering applies. Repair the narrow path before retrying.

## Diagnose a failed revision

Use when an update stalls, requests fail, or healthy replica count falls.

1. Compare `latest_revision_name` with the serving revision and inspect system logs. A failed Single-mode rollout can leave the previous revision serving. Check actual traffic before intervening.
2. Check CONTAINERAPPS-STD-005 and CONTAINERAPPS-STD-022. Compare the running image with the approved digest. Ask the registry owner to verify [token audience](https://learn.microsoft.com/en-us/azure/container-apps/managed-identity-image-pull), repository role and assignment to the attached identity. Test a fresh pull and verify another identity without access fails. Never enable registry passwords.
3. Check CONTAINERAPPS-STD-011, CONTAINERAPPS-STD-033 and CONTAINERAPPS-STD-034. Test `/startup`, `/ready` and `/live` on the image's private health listener, port 8081, in isolation. Require direct success only for the intended healthy state. A [redirect counts as success](https://learn.microsoft.com/en-us/azure/container-apps/health-probes), so reject login redirects.
4. Check CONTAINERAPPS-STD-010. Confirm at least two minimum replicas. Compare actual count, concurrent requests, quota and subnet headroom during a bounded test. Confirm scale-out and return towards the floor. If saturation persists, stop the test and review the threshold and capacity.
5. Start rollback if the new revision serves incorrect responses, misses the agreed health threshold or breaks access. If an external dependency failed, ask its owner to restore it first.

## Verify operations and rebuild

1. Verify CONTAINERAPPS-STD-008. Emit a non-sensitive test marker and correlate it with the release time. Find the marker in `ContainerAppConsoleLogs` and revision activity in `ContainerAppSystemLogs`. If absent, check the diagnostic categories and workspace destination. Missing events leave monitoring unproven.
2. Check CONTAINERAPPS-STD-006. Compare effective `listSecrets` and `jobs/start/action` permissions, including wildcards, with the secret owner's list. Remove excess grants through the identity owner. Block inline secrets and require [Key Vault references](https://learn.microsoft.com/en-us/azure/container-apps/manage-secrets) in any future secret design.
3. Check CONTAINERAPPS-STD-012 with security. Verify Defender Cloud Security Posture Management, Serverless Containers, Registry access and workload inventory. This [posture check](https://learn.microsoft.com/en-us/azure/defender-for-cloud/posture-for-serverless-containers) cannot establish runtime protection.
4. Verify CONTAINERAPPS-STD-014. Compare all four required tags on the environment, app and endpoint with the approved values. Correct drift in code and reconcile spend.
5. Inspect [environment health](https://learn.microsoft.com/en-us/azure/container-apps/environment) after route or policy changes. Escalate update blocks, idle environments and failed provisioning immediately. Identify the last healthy configuration.
6. If authorised to rebuild, use separate state, a new subnet and fresh names. Run the pattern's build and access checks with the retained digest. Switch clients only after response, access and logging tests pass. Keep the original available through the rollback window.

## Rollback

1. Pause releases. Record the serving revision and digest. If the old revision still serves correctly, leave it in place while correcting the failed candidate.
2. Check data and settings compatibility with the previous release. A schema change may require forward recovery. Stop and escalate to the data owner if reverting risks losing writes.
3. Restore the previous digest and compatible configuration in the reviewed inputs. Use a fresh `revision_suffix` and follow [Build it](../patterns/containers/containerapps-standard.md#build-it). Reject any plan that replaces the environment.
4. Confirm the new serving revision matches the retained digest, repeat private and denied requests, verify probe health and compare error rates. On failure keep the incident open.

## Not covered

The workload owner needs separate procedures for data recovery, secrets and jobs.
The platform owner needs a separate regional recovery design.

## Evidence to keep

Record times in UTC, approved release and rollback digests, scope, revision
status, tests, alerts, log timestamps, operator and recovery duration.
Keep private addresses, tokens, raw plans and customer data out of public evidence.
