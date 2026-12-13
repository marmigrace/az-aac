# Single Azure Firewall Policy example

Plan one standalone Standard policy with threat intelligence set to alert and deny.

**Replacing a policy or changing its settings can interrupt traffic across associated firewalls.**
Check for existing associations and rule groups before any change. Preserve
the previous configuration and rehearse recovery before a planned replacement.

## Overview

This root calls only the [Firewall Policy module](../../modules/networking/firewall-policy/README.md).
It creates no firewall, association or traffic rule. **Offline testing only.**
There is no backend configuration. Do not apply this root as supplied.

## Prerequisites

1. Use Terraform 1.11 or later within major version 1 with the locked AzureRM
   4.81.0 package. Automatic provider registration is off.
2. Before any later deployment, confirm Microsoft.Network registration, an
   existing resource group, an approved remote backend and scoped access.
3. Ask the security owner to assess threat blocking, false positives and
   resolver needs. The example includes no threat exemptions or custom DNS.
   Exclude network rules based on fully qualified domain names until the
   [DNS proxy and client settings](https://learn.microsoft.com/azure/firewall/dns-settings#dns-proxy)
   are in place.

## Usage

Supply `subscription_id`, `resource_group_name`, `location`, `name` and `tags`.
Use the [mock test](tests/baseline.tftest.hcl) for the shape of the four required
tags and synthetic inputs. Keep actual IDs, credentials, plans and state private.
Outputs are `id`, `name`, `sku` and `threat_intelligence_mode`.

## Testing

Run the following in this directory and then in the module directory.
Initialisation needs a local mirror or registry access. Even mock plans need
the provider to start locally.

```sh
terraform fmt -check -recursive
terraform init -backend=false -input=false -lockfile=readonly
terraform validate
terraform test
```

Expect all commands to pass. A later authorised plan should create exactly
one Standard policy with `Deny` and DNS proxy off. Stop if it includes rules,
associations, replacements or deletions. After any separately approved
association, verify effective rules, detection and blocking, then confirm
that operators receive alerts. No Azure test has run for this example.

## Operating limits and cost

The example supplies no parent policy, rule groups, monitoring or Premium
features. Built-in infrastructure exceptions still apply. Review the
[association costs](../../modules/networking/firewall-policy/README.md#operating-limits-and-cost)
and budget separately for firewall hours, processed data and log retention.
