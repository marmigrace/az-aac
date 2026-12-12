# Connectivity, desktop and AI evidence review

Checked 13 December 2026 against [main at e70659c](https://github.com/marmigrace/az-aac/tree/e70659cee1b70178e34299d2975d4e451c4d9e47).
Independent source review only. Azure tests **NOT RUN**. Human source approval and deployment approval remain open.

The independent reviewer compared the six primary standards and their evidence with Microsoft Learn and the
[AzureRM 4.81.0 release documentation](https://registry.terraform.io/providers/hashicorp/azurerm/4.81.0/docs).
The provider links below go to the exact version's documentation source or implementation.
API dates identify the provider's management interfaces. They do not pin a client or inference API.

## Wave 1

### Hybrid connectivity · networking-hybrid-standard

[VPN Gateway sizing](https://learn.microsoft.com/en-us/azure/vpn-gateway/about-gateway-skus)
lists Generation 2 VpnGw2AZ. The [creation tutorial](https://learn.microsoft.com/en-us/azure/vpn-gateway/create-routebased-vpn-gateway-portal)
allows active-active with Border Gateway Protocol (BGP) off.
[Active-active site-to-site VPN](https://learn.microsoft.com/en-us/azure/vpn-gateway/about-active-active-gateways)
needs two Standard static public addresses. Check both addresses for
[zone redundancy](https://learn.microsoft.com/en-us/azure/reliability/reliability-virtual-network-gateway) before claiming it.

The [gateway provider page](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/virtual_network_gateway.html.markdown)
lists a conflicting legacy SKU restriction for active-active mode.
The [provider validator](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/network/virtual_network_gateway_resource.go)
allows this Generation 2 SKU and passes the active-active and BGP flags independently.
Confirm that Microsoft.Network 2025-01-01 accepts this combination in the approved region.

Use the hub's recommended /26 or larger under HUB-STD-010. The [Azure minimum](https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-about-vpn-gateway-settings)
is /27 for this SKU. Keep subnet route propagation enabled even with BGP off on the gateway.
Reject a security group or default user route on GatewaySubnet. Leave peering transit unchanged.
The existing HUB-STD-008 Open Policy Agent rule rejects enabled transit even for a documented design.
The site owner must verify [both tunnels and asymmetric paths](https://learn.microsoft.com/en-us/azure/vpn-gateway/vpn-gateway-highlyavailable).
No carrier circuit is included. [ExpressRoute needs a separate encryption decision](https://learn.microsoft.com/en-us/azure/expressroute/expressroute-about-encryption).

### Edge traffic · networking-edge-global

[Traffic Manager](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-how-it-works)
answers Domain Name System (DNS) queries. Clients reach each [internet-facing origin](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-faqs) directly.
Both origin owners must validate client-facing certificate names, renewal, access controls, firewall coverage and cache rules.
An HTTPS [health probe](https://learn.microsoft.com/en-us/azure/traffic-manager/traffic-manager-monitoring)
checks certificate presence only. If all endpoints degrade, DNS can still return a degraded target.
Test both loss and restoration with fresh and cached answers. Keep the previous route alive during rollback.

Microsoft.Network 2022-04-01 supports a [priority profile](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/traffic_manager_profile.html.markdown)
and [external endpoints](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/traffic_manager_external_endpoint.html.markdown)
with distinct priorities from 1 to 1000. Stop if either hostname is unowned or resolves back to the profile.
Use authorised lab targets only. An enabled profile can probe targets even without a customer DNS change.

### Azure Virtual Desktop · compute-virtualdesktop-standard

Microsoft.DesktopVirtualization 2025-10-10 covers the [host pool](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/virtual_desktop_host_pool.html.markdown),
[workspace](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/virtual_desktop_workspace.html.markdown),
[application group](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/virtual_desktop_application_group.html.markdown)
and [association](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/virtual_desktop_workspace_application_group_association.html.markdown).
The pool and workspace default to public access. Check both controls explicitly.

Ask the subscription owner to verify [resource provider re-registration](https://learn.microsoft.com/en-us/azure/virtual-desktop/private-link-setup).
[Private Link](https://learn.microsoft.com/en-us/azure/virtual-desktop/private-link-overview) uses one shared global discovery endpoint for private discovery,
a feed endpoint per workspace and a connection endpoint per pool.
The discovery workspace remains publicly accessible. Never delete it during a lab clean-up.
Check the [separate DNS zones](https://learn.microsoft.com/en-us/azure/private-link/private-endpoint-dns)
and document the residual exposure under GR-001.
The [deployment](https://learn.microsoft.com/en-us/azure/virtual-desktop/deploy-azure-virtual-desktop) owner must verify entitlement, metadata region, join model and compatible hosts.
The pool and workspace need matching scopes. Their documented default is geographical. The provider exposes no deployment scope selector.
Stop if regional metadata storage is mandatory without proof of the resulting scope.
[Drain](https://learn.microsoft.com/en-us/azure/virtual-desktop/drain-mode) stops new sessions. Wait for existing sessions to clear.
Rebuild a test host and restore the profile before claiming [recovery](https://learn.microsoft.com/en-us/azure/virtual-desktop/service-architecture-resilience).

## Wave 2

### Microsoft Foundry · ai-foundry-standard

The [Foundry project model](https://learn.microsoft.com/en-us/azure/foundry/how-to/create-projects)
uses Microsoft.CognitiveServices/accounts of kind AIServices, SKU S0, with project management enabled and a managed identity.
[Projects](https://learn.microsoft.com/en-us/azure/templates/microsoft.cognitiveservices/accounts/projects)
are child resources. AzureRM uses Microsoft.CognitiveServices 2026-03-01 for the
[account](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/cognitive_account.html.markdown),
[project](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/cognitive_account_project.html.markdown)
and [optional model deployment](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/cognitive_deployment.html.markdown).
The [provider project validator](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/cognitive/validate/account_project_name.go)
requires 2 to 64 characters. Confirm the safety policy exists on the target account before opting into a model.
Check [account-level private access](https://learn.microsoft.com/en-us/azure/foundry/how-to/configure-private-link),
[project permissions](https://learn.microsoft.com/en-us/azure/foundry/concepts/rbac-foundry) and denied cross-project calls separately.

[Standard deployments](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types)
can process across regions in the selected Azure geography. Global and Data Zone options have different boundaries.
Stop for a single-region processing requirement without explicit evidence. Check
[data handling and abuse monitoring](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/openai/data-privacy),
[model quota](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/quotas-limits)
and [retirement](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirements) before enabling inference.
[Instant access preview](https://learn.microsoft.com/en-us/azure/foundry/concepts/instant-models) can allow calls without a deployment in eligible projects.
Verify both instant access and Auto model routing restrictions before granting inference rights. A zero deployment count cannot establish zero spend.

The [provider defaults to permanent purge on destroy](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/guides/features-block.html.markdown).
Require `cognitive_account.purge_soft_delete_on_destroy = false` in every calling provider.
[Account recovery](https://learn.microsoft.com/en-us/azure/ai-services/recover-purge-resources) has a 48-hour window and prerequisites.
Do not assume a restored account recovers project state or model capacity.

### AI Search · ai-search-standard

The [search provider](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/search_service.html.markdown)
uses Microsoft.Search 2025-05-01. [Private endpoints](https://learn.microsoft.com/en-us/azure/search/service-create-private-endpoint)
need Basic or higher. Validate private DNS and denied public access.
For [role-only access](https://learn.microsoft.com/en-us/azure/search/search-security-enable-roles), disable local authentication and omit `authentication_failure_mode`.
The [provider read path](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/search/search_service_resource.go#L665-L693)
requests admin and query keys and writes returned values to state.
Verify list permissions and restrict encrypted state, saved plans and logs. Never publish them.

[Dedicated capacity](https://learn.microsoft.com/en-us/azure/search/search-capacity-planning)
equals partitions times replicas. Standard supports up to 36 units and partitions of 1, 2, 3, 4, 6 or 12.
This S1 example limits both axes to 1, 2 or 3. One replica is a test choice with no availability agreement.
[Service limits](https://learn.microsoft.com/en-us/azure/search/search-limits-quotas-capacity)
depend on tier, creation date and region. The availability agreement needs at least two replicas for queries or three for queries and indexing.
Test [schema, writer, reader and document access](https://learn.microsoft.com/en-us/azure/search/search-security-rbac) separately.
[Rebuild beside the original](https://learn.microsoft.com/en-us/azure/search/search-howto-reindex)
from authoritative synthetic records and compare results before switching consumers.

### AI gateway · ai-gateway-standard

[AI gateway capabilities](https://learn.microsoft.com/en-us/azure/api-management/genai-gateway-capabilities)
depend on the existing API Management tier. The [classic internal network](https://learn.microsoft.com/en-us/azure/api-management/api-management-using-with-internal-vnet)
supports Developer and Premium. Keep Developer for the lab under APIM-STD-001.
Microsoft.ApiManagement 2022-08-01 supports an
[API](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/api_management_api.html.markdown),
[operation](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/api_management_api_operation.html.markdown)
and [API policy](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/api_management_api_policy.html.markdown).
Check the full parent resource ID and provider subscription before writing.
Reject a shared API, an unrelated revision or an inherited deletion lock that prevents cleanup.
Only the policy is managed. The [provider create check](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/apimanagement/api_management_api_policy_resource.go)
normally refuses an existing policy. Stop if one exists. Keep access blocked during attachment and removal.

Check [inheritance](https://learn.microsoft.com/en-us/azure/api-management/api-management-howto-policies) in every section.
A parent [backend ID](https://learn.microsoft.com/en-us/azure/api-management/set-backend-service-policy)
cannot be overridden by a child base URL. Check effective routing before sending any request.
Validate [tenant, client and audience](https://learn.microsoft.com/en-us/azure/api-management/validate-azure-ad-token-policy).
Require the [optional access-token claim](https://learn.microsoft.com/en-us/entra/identity-platform/optional-claims-reference)
`idtyp=app` and the adopter-defined [application role](https://learn.microsoft.com/en-us/entra/identity-platform/howto-add-app-roles-in-apps) `AI.Invoke`.
Test missing, delegated and wrong-role credentials. Do not capture tokens.
[Managed identity](https://learn.microsoft.com/en-us/azure/api-management/authentication-managed-identity-policy)
does not verify the token destination. Allow only the approved backend and suppress [unmatched query parameters](https://learn.microsoft.com/en-us/azure/api-management/rewrite-uri-policy).
Remove `x-policy-id` to prevent a caller selecting [request-level guardrails](https://learn.microsoft.com/en-us/azure/foundry/guardrails/how-to-create-guardrails).
Do not rely on header deletion to disable [gateway tracing](https://learn.microsoft.com/en-us/azure/api-management/api-management-howto-api-inspector).
Restrict tracing permissions and use synthetic requests.
The [stable chat specification](https://github.com/Azure/azure-rest-api-specs/blob/main/specification/cognitiveservices/data-plane/OpenAIInference/stable/2024-10-21/inference.json)
confirms the deployment-specific path in the 2024-10-21 fixture.
The [v1 interface](https://learn.microsoft.com/en-us/azure/foundry/openai/api-version-lifecycle) differs.
Confirm the exact API date and model pairing. Reject migration by URL substitution alone.
[Rate limit by key](https://learn.microsoft.com/en-us/azure/api-management/rate-limit-by-key-policy)
excludes Consumption, limits renewal periods to 300 seconds and can overshoot.
Expect 429 for the one-minute limit. The [daily quota](https://learn.microsoft.com/en-us/azure/api-management/quota-by-key-policy)
uses a separate key and a fixed 86,400-second window. Expect 403 and Retry-After on exhaustion.
[Metric emission](https://learn.microsoft.com/en-us/azure/api-management/emit-metric-policy)
needs Application Insights, API logging and custom metrics with dimensions.
Map each API ID to its one approved caller. The admission counter omits failed authentication and cannot measure model tokens, latency or failures.
Reconcile usage with actual bills. Test synthetic markers against both inherited and API-specific
[logging settings](https://learn.microsoft.com/en-us/azure/api-management/monitor-api-management).

## Policy and acceptance gaps

Two GR-001 controls check the public network setting. Both Azure Policy
definitions default to audit. Neither has been assigned by this work.
The policy owner still needs to verify the resource aliases, assignments
and behaviour in Azure.

| Resource | Checkov | Open Policy Agent | Azure Policy |
| --- | --- | --- | --- |
| Foundry account of kind `AIServices` | [Check](../../../infra/policy-as-code/checkov/microsoft-foundry/checks/GR_001_foundry_network.py) | [Rule](../../../infra/policy-as-code/opa/microsoft-foundry/GR_001.rego) and [tests](../../../infra/policy-as-code/opa/microsoft-foundry/GR_001_test.rego) | [Account definition](../../../infra/policy-as-code/azure-policy/microsoft-foundry/GR-001-microsoft-foundry-public-access.json) |
| Azure AI Search | [Check](../../../infra/policy-as-code/checkov/ai-search/checks/GR_001_aisearch_network.py) | [Rule](../../../infra/policy-as-code/opa/ai-search/GR_001.rego) and [tests](../../../infra/policy-as-code/opa/ai-search/GR_001_test.rego) | [Service definition](../../../infra/policy-as-code/azure-policy/ai-search/GR-001-ai-search-public-access.json) |

Check private endpoints, DNS, bypass, egress and client access separately.
The other four components lack service-specific GR-001 checks in these policy layers.
The existing virtual network controls cover supporting subnet settings only.
Across all six, GR-002 encryption and GR-003 allocation still need service-specific
coverage in Checkov, Open Policy Agent and Azure Policy.
For untaggable children, record the approved parent allocation. Do not assume inheritance.

The [source excerpts](../../../sources/claims/evidence-review.yaml) support the Microsoft Learn references.
Provider source links identify the reviewed version. No approval records changed.
