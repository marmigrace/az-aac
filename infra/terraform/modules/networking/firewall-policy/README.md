# Standard Azure Firewall Policy

Create a standalone Standard policy with threat intelligence set to alert and deny.

**Changing a shared policy can interrupt traffic on every associated firewall.**
Changing its name, resource group, region or tier forces replacement. Before a
change, inventory all associations, child policies and rule groups. Preserve the
previous configuration and agree a rollback and client test with each owner.

## Overview

By default the module creates one policy without user rules. Set
`network_rules` to add one priority 100 network collection group. Each key
identifies a reviewed flow between two IPv4 hosts on one TCP or UDP port.
Removing a flow withdraws its allow rule. Removing the last one removes the
group. Check new sessions in both directions after each change.

The [landing zone](../../../environments/reference-landing-zone/README.md)
uses the same matrix for the workload security groups. The policy module
creates no firewall, association, parent policy, role assignment or alert destination.
The service has [built-in infrastructure allowances](https://learn.microsoft.com/azure/firewall/rule-processing#infrastructure-rule-collection).
An empty user rule set does not establish that every packet is denied.

| Setting | Proposed behaviour and decision |
| --- | --- |
| Standard tier | Use for the reviewed Standard firewall design. Assess Premium separately if intrusion detection or encrypted traffic inspection is required. |
| Threat intelligence | `Deny` selects [alert and deny](https://learn.microsoft.com/azure/firewall/threat-intel) for threat matches. The service default is alert only. This stricter proposal has no allowlist. The security owner must assess false positives and approve its use. |
| Name resolution | Leave the [Domain Name System (DNS) proxy](https://learn.microsoft.com/azure/firewall/dns-settings) off with no custom servers. Exclude network rules based on fully qualified domain names until a separate design enables the proxy and configures clients to use it. |

The module uses [AzureRM 4.81.0](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/website/docs/r/firewall_policy.html.markdown)
directly for this single resource. It exposes the tier, threat handling and DNS
settings to plan tests without a new provider or an unverified Azure Verified
Module release. See the [provider implementation](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/firewall/firewall_policy_resource.go).

## Prerequisites

1. Confirm the security owner has reviewed the proposed protections and the
   required traffic matrix. This module cannot establish that approval.
2. Choose an existing resource group and a supported region. Check that the new
   policy name is unused. Assign one owner to each rule group and firewall association.
3. Plan detections, log retention, operator notifications and response procedures
   before any association. The module configures none of these.

## Usage

```hcl
module "firewall_policy" {
  source              = "../../modules/networking/firewall-policy"
  name                = var.name
  resource_group_name = var.resource_group_name
  location            = var.location
  tags                = var.tags
}
```

Supply the group name, region and a name with 2 to 80 characters.
The [Azure naming table](https://learn.microsoft.com/azure/azure-resource-manager/management/resource-name-rules#microsoftnetwork)
starts at one character. The [pinned provider validator](https://github.com/hashicorp/terraform-provider-azurerm/blob/v4.81.0/internal/services/firewall/validate/firewall_policy_name.go)
requires at least two. Include nonblank `cost_centre`, `owner`, `environment`
and `data_classification` tags under GR-003. Outputs are `id`, `name`, `sku`
and `threat_intelligence_mode`. The separate firewall module takes an approved
policy ID as `firewall_policy_id`.

## Testing

Follow the [standalone example](../../../examples/firewall-policy/README.md).
The NSI-STD-014 mock plan checks configuration only. The security owner must
still record the risk assessment and verify detection, blocking and alert
delivery in a separately authorised environment.

## Operating limits and cost

Review the [policy charging model](https://learn.microsoft.com/azure/firewall-manager/policy-overview#pricing)
when associations change. Microsoft lists no policy charge for zero or one
associated firewall and a fixed charge for multiple associations. Estimate
firewall, processing and telemetry costs separately. Reconcile the total under
NSI-STD-017. Test changes with fresh connections and review existing sessions.
