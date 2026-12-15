# Deployment handover for the six offline candidates

**Azure tests NOT RUN. Do not deploy from this draft.** A successful mock plan does not grant permission to spend or change Azure.
[Implementation issue #210](https://github.com/marmigrace/az-aac/issues/210) covers offline work.
[Issue #140](https://github.com/marmigrace/az-aac/issues/140) concerns programme order only.

## Start here after reset

Verify existing permissions with the access owner. Stop if access is missing. Ask that owner to make any separately approved permission changes.

1. Confirm the reviewed commit, the [offline results](validation.md), earlier batch evidence, human review and separate live approval. Check [provider and service constraints](evidence-review.md). Resolve every blocker for the chosen service.
2. Use only one isolated lab at a time. Record the authorised subscription, region, dedicated group, permissions, rollback owner, stop time and agreed cost ceiling privately. Recheck current charges and available capacity. Include dependencies, idle time and teardown. Issue [#140](https://github.com/marmigrace/az-aac/issues/140) proposes proof under $20. Confirm the currency, period, previous spend and remaining allowance with the owner. Stop if any are unknown or the full estimate cannot fit the approved balance. Never assume a fresh allowance for each service. Never order a circuit or buy capacity.
3. Use the service slug below to select `infra/terraform/examples/<slug>/` and its matching module under `infra/terraform/modules/<domain>/<slug>/`. Start from a clean checkout. Use the provider versions in that example. Inspect every test for a mock and plan-only runs before executing it.
4. Run the following in **both** the module and example without an Azure session. In the example, append `-lockfile=readonly` to the initialisation command. Stop on any failure or unplanned skip.

   ```sh
   terraform fmt -check -recursive
   terraform init -backend=false -input=false
   terraform validate
   terraform test
   ```

5. Run `python3 scripts/check.py` from the integrated repository. Recheck the [integration record](shared-changes.md), primary requirement [trace](requirements.md), policy tests and controls. Do not treat an unmatched policy as a pass. Check the [combined review](../pattern-delivery/reconciliation.md) and resolve any later changes with the owner.
6. Use a separate clean directory for any authorised deployment. Set `LAB_DIR` to a protected directory outside the checkout. Keep a unique backend key per service and run. Obtain Entra access to the specific state container, including blob lease and write rights. Verify state encryption, recovery, access logs and locking. Do not store keys, credentials or client secrets in files.
7. Configure the partial `azurerm` backend in `$LAB_DIR/lab.hcl`. Supply `resource_group_name`, `storage_account_name`, `container_name` and `key` for state. The example sets `use_azuread_auth = true`. Check the backend subscription and intended workload subscription independently. Use the approved short-lived identity.
8. Populate `$LAB_DIR/lab.tfvars` with the inputs below. Never use mock identifiers or hostnames. Verify resource provider registration beforehand. None of the examples registers providers. Stop if the identity has unexpected privileges or the state key is shared.
9. Follow the linked pattern to initialise, save and inspect the lab plan. Keep binary plans, JSON and state private. Reject deletes, replacements, unexpected updates, shared resource changes or unapproved targets. For the AI policy, require an independent access block before touching a child route.
10. Obtain a review of that exact saved plan before applying it. After the approved change, record resource read-back separately from client, denial, failure, recovery, telemetry and cost tests. Stop on unexpected behaviour. Follow the linked runbook before cleanup.

Check the [network foundations handover](../network-foundations/README.md) before relying on private access.
The [zone outputs](../../../infra/terraform/modules/networking/private-dns-zone/outputs.tf) identify a zone and links. Use an existing zone through its owner.
The [foundation endpoint component](../../../infra/terraform/modules/networking/private-endpoint/README.md) accepts only a container registry and its private zone.
Do not pass a Foundry account, Search service or desktop resource to it. Obtain service-specific endpoint, zone group, resolver and client arrangements from their owners.
Record the reason, compensating controls, accountable approver and expiry or review date under [GR-001](../../../architecture/standards/all-resources/GR-001-network-isolation.md) before exposing the VPN addresses, edge sites or public desktop discovery path.

## Inputs and evidence

All six examples require `subscription_id`. Except the gateway policy, supply `resource_group_name`, `name` and `tags` with `owner`, `environment`, `cost_centre` and `data_classification`.
Supply `location` except for global Traffic Manager and the existing API Management service.
The remaining inputs are listed by service. The example's `variables.tf` is authoritative.

Keep a restricted folder per service and run. Store `scope.md`, `plan-review.md`, `as-built.md`, the two service records below, `alerts.md`, `cleanup.md` and `cost.md`.
Each record needs the commit, input and plan digests, UTC window, tester role, expected and observed results, evidence location and status.
Use PASS, FAIL, BLOCKED or NOT RUN for each test. Omit IDs, internal addresses, bodies, token values, raw logs and personal details from shared evidence.

The [draft read-back mappings](readback/) cover the six service slugs. The shared harness is unchanged.
After kit approval, put the reviewed mapping at `infra/tests/azure/<slug>/as-built.yaml` in a disposable checkout. Verify the API version and actual field casing first.
For services with checks, run `python3 scripts/check_as_built.py "$slug" --terraform-dir "$root" --evidence "$LAB_DIR/as-built.md"` from the repository root.
Set `root` to the authorised example directory and `slug` to its exact folder name. Review failures and each manual row against the pattern. Record the reason for every excluded case. Only test applicable behaviour, including child resources outside the primary read.
For AI gateway use manual effective-policy inspection only. Raw policy XML can disclose sensitive configuration and a child document cannot establish inherited behaviour.

## Wave 1

### Hybrid connectivity

Use [networking/hybrid-connectivity](../../../infra/terraform/examples/hybrid-connectivity/README.md), its [pattern](../../../architecture/patterns/networking/hybrid-standard.md) and [runbook](../../../architecture/runbooks/hybrid-connectivity.md).
Azure tests **NOT RUN**.

- Supply `gateway_subnet_id` and ordered `public_ip_ids`. Require an unused hub GatewaySubnet, two static Standard addresses with the approved zone configuration and the network owner's sign-off. Use the deployment subscription for the subnet and both addresses. Keep propagation enabled. Do not attach the workload spoke route table or a network security group to GatewaySubnet.
- Verify gateway read, write and delete permissions in the lab, plus subnet and IP read and join. No route, peering, circuit or production connection rights are required.
- Expect one VpnGw2AZ Generation2 route-based gateway, active-active with BGP off. Check both attachments and zone attributes. No tunnel is expected. Record `gateway-bindings.md`.
- Without approved peers, leave tunnel, encryption, throughput and failover evidence NOT RUN. Otherwise test authorised paths, denials, direction and recovery under the site owner's change. Record `site-paths.md`.
- Stop without pricing for gateway hours and IPs. Restore site configuration through its owner. Remove only the unattached lab gateway. Retain supplied addresses and the subnet.

### Edge traffic management

Use [networking/edge-traffic-management](../../../infra/terraform/examples/edge-traffic-management/README.md), its [pattern](../../../architecture/patterns/networking/edge-global.md) and [runbook](../../../architecture/runbooks/edge-traffic-management.md).
Azure tests **NOT RUN**.

- Supply `endpoints.primary`, `endpoints.secondary` and `probe_path`. Obtain both site owners' consent for public probes. Check aliases for loops. Require certificate ownership, a safe write strategy and estate-wide approval for the public design.
- Verify read, write and delete permissions on the Traffic Manager profile and external endpoints. No zone writes. Expect a Priority profile with a 30-second DNS lifetime and two enabled registrations, priorities 1 and 2. Check HTTPS readiness and expected 200 on both sites.
- Record `dns-selection.md` for fresh and cached answers. Record `site-failover.md` for certificate validation, unauthorised request denial, cache isolation, failure and restoration. Existing sessions may persist. Stop if either site is unhealthy before rehearsal.
- Price both sites, queries, transfer and probes. Revert readiness and priority. Check no aliases reference the profile before removing its registrations and profile. Never change shared DNS.

### Virtual Desktop

Use [compute/virtual-desktop](../../../infra/terraform/examples/virtual-desktop/README.md), its [pattern](../../../architecture/patterns/compute/virtualdesktop-standard.md) and [runbook](../../../architecture/runbooks/virtual-desktop.md).
Azure tests **NOT RUN**.

- Supply `host_subnet_id`, `session_host_ids`, `max_sessions` and `required_sessions`. Require two or more compatible VM hosts from their owner. Confirm metadata geography, supported image, licences, agent, approved join, profile backup and discovery, feed and connection paths.
- Verify management access is limited to the pool, workspace, desktop group and association. Have separate owners manage registration, endpoint approval, assignment and Conditional Access. Never put registration material in Terraform.
- Expect four control-plane objects, a private pool and workspace, breadth-first placement and the approved session cap. Host inventory is a declaration. Match actual network interfaces and registrations separately.
- Capture `login-drain.md` for permitted and denied logins, required multifactor checks and one-host drain. Capture `profile-restore.md` for marker recovery and measured capacity. Stop for inadequate surviving capacity or uncertain VM and storage costs.
- Revert the host image or profile mapping through its owner. Drain users and ask the owners to remove test grants and registrations. Detach dedicated endpoints and retire only the four lab objects. Preserve discovery, VMs and profiles.

## Wave 2

### Microsoft Foundry

Use [ai/microsoft-foundry](../../../infra/terraform/examples/microsoft-foundry/README.md), its [pattern](../../../architecture/patterns/ai/foundry-standard.md) and [runbook](../../../architecture/runbooks/microsoft-foundry.md).
Azure tests **NOT RUN**.

- Supply `project_name` and leave `model = null`. Require account and project management rights only, private network support and an owner for identity and DNS. Check processing geography, state, retention, outbound paths and instant access independently.
- Expect an S0 AIServices account, project management enabled, system identities on both, default deny, no public or key access, and zero explicit deployments. Verify project membership, denied access and private DNS in `project-access.md`. A model-free test ends here.
- For a separately approved model test, verify existing deployment rights. Supply `model.deployment_name`, `name`, `version`, `capacity` and `rai_policy_name` within that object. Check Standard quota, exact version support, safety settings and token budget. Stop on unapproved processing boundaries.
- Follow the separate model plan, approval and apply steps in the pattern. Verify the live deployment settings against the approval before inference.
- Use `model-evaluation.md` for synthetic responses, misuse refusal, throttling, safety and recovery. Keep inference NOT RUN if excluded. Stop callers, remove a lab deployment, detach dedicated endpoints and remove project then account. No purge.

### AI Search

Use [ai/ai-search](../../../infra/terraform/examples/ai-search/README.md), its [pattern](../../../architecture/patterns/ai/search-standard.md) and [runbook](../../../architecture/runbooks/ai-search.md).
Azure tests **NOT RUN**.

- Supply `replicas` and `partitions`. Each permits 1 to 3. Check S1 regional supply and the hourly cost of their product. Stop unless the entire window is funded. One replica is a lab option only.
- Require service management plus provider access to list admin and query keys. Protect state even with keys disabled. The network owner supplies connectivity. Use separate service, index writer and reader permissions.
- Expect the selected unit count, no public access, trusted bypass or local authentication. Check private access, key-only refusal, reader write denial and denial to an unassigned identity.
- Use `index-access.md` for the three-record orchid test. Record exact key sets per identity and the denied document lookup. Rebuild into a second index and compare counts, key sets, denials and elapsed time in `index-recovery.md`.
- Revert the test client to the original index. Preserve source data. Remove disposable indexes, dedicated network attachments and the isolated service after confirming zero dependants.

### AI gateway

Use [ai/ai-gateway](../../../infra/terraform/examples/ai-gateway/README.md), its [pattern](../../../architecture/patterns/ai/gateway-standard.md) and [runbook](../../../architecture/runbooks/ai-gateway.md).
Azure tests **NOT RUN**.

- Supply `api_management_id`, `api_name`, `tenant_id`, `client_id`, `audience`, `backend_host`, `deployment_name`, `api_version`, `calls_per_minute` and `calls_per_day`.
- The [API Management example](../../../infra/terraform/examples/api-management/outputs.tf) exports `service_id` for `api_management_id`. Confirm `network_type`, `sku_name` and the backend grant for `principal_id` with the service owner. Confirm the exact provider subscription and service with the gateway owner. Supply the child API separately.
- Require an internal classic Premium or lab Developer service, one isolated HTTPS POST, no local API policy, no conflicting inherited backend and an external deny during attachment. Confirm the parent subscription, identity, scoped model grant, private destination and custom metric sink.
- Confirm the provider subscription matches the parent ID. A module precondition rejects a mismatch. Allow policy read, write and delete on that API only, with read access to effective policies. Do not change locks. Stop without an approved model, controlled request budget, app-only claim and role, or an independent way to deny access.
- Expect one API policy only. Compare the effective XML and caller and backend identities. Test wrong credentials, direct model denial, substituted routes, header overrides and no alternate model on failure. Record `policy-effective.md`.
- Use `quota-redaction.md` for 429 rate and 403 daily responses, usage, latency and absence of synthetic payload markers in every log sink. Stop immediately on leakage. Request limits cannot bound token cost.
- Deny access, return to the reviewed mapping or remove only the new policy behind the deny. Confirm the parent and operation remain untouched.

## Close each lab

1. Review a saved cleanup plan with the owner. Require the exact disposable addresses only. Never remove an existing resource group, service, DNS zone, identity or other owner's dependencies.
2. Carry out the approved cleanup through the owning state and reconcile Azure inventory with the original inventory. Escalate residual billing or blocked deletion immediately. Never disable a lock to finish a test.
3. Record recovered service, removed objects, retained dependencies, tag allocation, outstanding charges and a later cost reconciliation. Stop before the next service if an approval, cleanup or cost check remains open.
