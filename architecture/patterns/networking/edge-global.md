---
type: pattern
maturity: guidance
sources_checked: '2026-12-13'
review_by: '2027-03-13'
---

# Direct global clients to a standby endpoint with Traffic Manager

Guidance, version 0.1, 13 December 2026. Edge platform owner.
Catalogue `networking-edge-global`. Azure plan, deployment and traffic tests **NOT RUN**.

## Use this pattern?

The [module](../../../infra/terraform/modules/networking/edge-traffic-management/) creates a Traffic Manager profile
and two external endpoints. [Priority routing](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-routing-methods)
prefers the healthy primary. Clients resolve the service name through the Domain Name System (DNS)
and [connect directly](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-how-it-works).
Choose this [networking option](../../tech-select-guide/technology-selection-guide-networking.md)
only when each internet-facing endpoint can secure and serve the application independently.

**Changing DNS cannot recall a cached answer or move an existing session.**
The profile supplies no proxy, certificates, web application firewall, response cache or shared DNS records.

| Do not use it when | Why | Instead |
| --- | --- | --- |
| The origin must stay private or requests need central inspection | Clients reach the published target directly | Assess Front Door Premium and supported private origins in the [edge design](../../reference-architectures/networking/edge-connectivity-traffic-management-platform.md). |
| Recovery needs a guaranteed short switchover | Probes, caches and reconnect behaviour add delay | Test a proxy or application-controlled failover against the target. |

Price DNS queries, endpoint monitoring, both sites, transfer and log retention.
Stop if either endpoint lacks public exposure approval, standby capacity or test funding.

### What you supply

Use the [edge example](../../../infra/terraform/examples/edge-traffic-management/).

| Input | What to give | From |
| --- | --- | --- |
| `subscription_id`, `resource_group_name`, `name`, `tags` | Isolated scope, unused profile and DNS label, allocation tags | Platform owner |
| `endpoints` | Distinct `primary` and `secondary` full hostnames for controlled test sites | Application owner |
| `probe_path` | Read-only readiness path returning 200 only while the site can serve traffic | Application owner |
| Deployer identity | Manage the profile and its external endpoints in the test group | Access owner |
| State backend | Protected `azurerm` storage with a key dedicated to this test profile | State owner |

### Decide before you create it

| Choice | What is lost | How to avoid it |
| --- | --- | --- |
| Probe targets | A new monitor can contact the wrong site, even without a customer alias | Verify both hostnames, site consent and the full alias chain. Reject loops back to the profile. |
| Delete a [profile](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs/resources/traffic_manager_profile) or change its name, group or DNS label | Aliases can dangle and clients can lose service | Inventory references, remove test aliases separately and observe cache expiry before release. |
| Change endpoint priority | Concurrent writers may diverge across sites | Agree replication, write ownership and rollback with the data owner first. |

## Logical diagram

This view separates the DNS answer from the application request and probe.
[Editable drawing](../../diagrams/networking-edge-global-logical.drawio), guidance 0.1, edge platform owner.

![Traffic Manager selects a target through DNS. Clients reach one of two independently secured sites.](../../diagrams/networking-edge-global-logical.drawio.svg)

The profile and endpoint registrations belong to this example. The two sites, their certificates and the customer alias remain external.

## Assumptions, dependencies and constraints

| Dependency or constraint | Provided by | How to check |
| --- | --- | --- |
| Direct access and [inspection](../../standards/network-security-inspection.md) | Security owner | Verify authorised exposure under GR-001 and deny unauthorised requests at each site. |
| Certificates and routing | DNS and site owners | Check the application name, certificate chain, expiry and approved transport at each target independently. |
| Readiness and telemetry | Operations | Test the probe with each target's hostname. Send no credentials or user content. Collect [monitoring](../../standards/azure-monitor.md) and site logs. |

### Well-Architected trade-offs

| Pillar | Decision and evidence |
| --- | --- |
| Reliability | Measure both fresh lookups and clients holding the old address. Both sites can fail together. |
| Security | Each target enforces authentication and transport security, even when clients bypass DNS. |
| Cost Optimization | Compare standby capacity and query volume with the recovery time gained. |
| Operational Excellence | Keep DNS, application readiness and certificate alerts separate so responders can isolate failures. |
| Performance Efficiency | Priority favours the designated site over proximity. Measure client latency at both sites under peak demand. |

## Build it

From the example directory, set `LAB_DIR` to a protected directory outside this repository.
Keep a separate directory for each service's settings and saved plan.
These steps have not been run as written. Never point the example at a live service.

1. Confirm both site owners approve probes. Verify the endpoints serve the same synthetic response under the intended host header.
2. Run `terraform init -backend-config="$LAB_DIR/lab.hcl"` in the example using the isolated state settings. Verify the expected key.
3. Run `terraform plan -var-file="$LAB_DIR/lab.tfvars" -out="$LAB_DIR/lab.plan"` and `terraform show "$LAB_DIR/lab.plan"`. Expect one profile, priorities 1 and 2 and a 30-second DNS lifetime. Reject zone changes or replacement.
4. Check HTTPS on port 443, a 30-second interval, 10-second timeout and three tolerated failures. Require a 200 response on the common path.
5. Apply the approved file with `terraform apply "$LAB_DIR/lab.plan"`. Query the returned profile name and confirm primary selection. Leave shared DNS unchanged.
6. Test both targets using the intended application hostname and certificate validation. Reject unauthorised users, unsupported hosts and cross-user cache reuse at both sites.

## Requirement inheritance

Apply the [edge standard](../../standards/edge-traffic-management.md) to this DNS variant.
Inherited tasks include endpoint controls operated outside Terraform.

| ID | Disposition | Delivery or check |
| --- | --- | --- |
| EDGE-STD-001 | Inherited | Record the need for direct HTTPS, DNS selection and independent inspection on both targets. |
| EDGE-STD-002 | Not applicable | No Front Door backend ranges apply to direct clients. Each site restricts its own ingress. |
| EDGE-STD-003 | Not applicable | Neither site receives requests from an authorised Front Door profile. |
| EDGE-STD-004 | Not applicable | This design requires public targets and creates no Front Door private origin. |
| EDGE-STD-005 | Inherited | Review privileges separately for the profile, aliases, certificates and endpoints. |
| EDGE-STD-006 | Not applicable | Traffic Manager terminates no proxy leg. Test client-to-site encryption under GR-002. |
| EDGE-STD-007 | Inherited | Each site owner proves renewal and triggers an expiry alert for the service certificate. |
| EDGE-STD-008 | Inherited | Check normal, degraded and unavailable readiness responses against application availability. |
| EDGE-STD-009 | Inherited | Time failover and failback for fresh and cached clients against the owner's recovery target. |
| EDGE-STD-010 | Inherited | Collect endpoint status and DNS volume centrally. Correlate site requests, enforcement logs and client probes. |
| EDGE-STD-011 | Inherited | Where a site requires a production web application firewall, verify prevention with safe blocked and valid fixtures. |
| EDGE-STD-012 | Not applicable | No Front Door response cache exists here. Disable caching of personalised responses at the sites and test two users. |
| EDGE-STD-013 | Not applicable | The selected product is Traffic Manager. |
| EDGE-STD-014 | Inherited | Review hostname, priority, probe and caching changes with rollback settings. Repeat site and client tests. |
| EDGE-STD-015 | Inherited | Compare measured query, monitor and site costs with the agreed edge budget. |

## Run it

The edge team operates routing. Application owners operate the targets.
Use the [edge runbook](../../runbooks/edge-traffic-management.md). Recovery remains untested.

| Alert | Signal | Response |
| --- | --- | --- |
| Healthy probe but client failure | Certificate or application test | Inspect name, chain and renewal. [HTTPS monitoring](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-monitoring) checks certificate presence only. |
| Both sites degraded | Endpoint health and client failures | Restore a site immediately. DNS may still return a degraded target. Enforce safe failure at each application. |

| Change | How to do it safely |
| --- | --- |
| Rehearse failover | Fail only primary readiness in the lab. Confirm secondary selection and successful reconnect. Restore readiness, then confirm primary return. |
| Roll back | Restore the reviewed priorities and health settings. Compare multiple resolvers and real clients before withdrawing the standby. |

## Gaps and limits

No probe proves data consistency. No shared DNS change is authorised.
The [guardrail register](../../standards/all-resources/coverage.yaml) shows no specific Checkov, OPA or Azure Policy proof for this profile's GR-001 access, GR-002 transport or GR-003 tags.

## Sources

[ADR-0001](../../standards/decisions/0001-hub-spoke-private-link-networking.md) informs the public access decision.
[Evidence and open checks](../../../sources/claims/edge-global.yaml) distinguish endpoint monitoring from client security.
