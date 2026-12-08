# Resource naming convention

Community default for names in this repository, based on the Cloud Adoption
Framework pages
[Define your naming convention](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-best-practices/resource-naming)
and
[Abbreviation recommendations](https://learn.microsoft.com/azure/cloud-adoption-framework/ready/azure-best-practices/resource-abbreviations),
checked 8 December 2026. Microsoft expects each organisation to tailor its own.
Change this one to suit yours, before you deploy: most Azure names cannot be
changed afterwards.

## Format

`<type>-<workload>-<environment>-<region>-<instance>`

| Part | Meaning | Example |
| --- | --- | --- |
| type | Microsoft's abbreviation for the resource | `vnet` |
| workload | Your application or project | `orders` |
| environment | `dev`, `test`, `prod` or your own set | `test` |
| region | The Azure region name | `australiaeast` |
| instance | Three digits | `001` |

Example: `vnet-orders-test-australiaeast-001`.

The component order is this repository's choice; Microsoft's examples vary by
resource. Workload, environment and region are your inputs. Leave out a part
only when a length limit forces it, region first.

Key vault names are limited to 3 to 24 characters, so the full format does not
fit: `kv-orders-test-australiaeast-001` is 32 characters. Leave out the region,
for example `kv-orders-test-001`.

Storage accounts and container registries cannot use hyphens: write the same
parts together. A registry name can keep the region, for example
`crorderstestaustraliaeast001`. A storage account name cannot, for example
`storderstest001`.

Key vault, container registry and storage account names must be globally unique,
so a name that follows this format can already be taken.

Never put personal or confidential information in a name or tag. Check each
resource's
[length and character rules](https://learn.microsoft.com/azure/azure-resource-manager/management/resource-name-rules).

## Abbreviations used here

| Resource | Abbreviation |
| --- | --- |
| Resource group | `rg` |
| Virtual network | `vnet` |
| Subnet | `snet` |
| Network security group | `nsg` |
| Private endpoint | `pep` |
| Storage account | `st` |
| Container registry | `cr` |
| AKS cluster | `aks` |
| PostgreSQL flexible server | `pgsql` |
| Event Hubs namespace | `evhns` |
| Event hub | `evh` |
| Event hub consumer group | `evhcg` |
| Key vault | `kv` |
| Log Analytics workspace | `log` |
| Managed identity | `id` |

Use Microsoft's list for anything else.

## Names that must differ

- Azure fixes some subnet names, such as `GatewaySubnet` and
  `AzureFirewallSubnet`.
- A private DNS zone is named after its domain.
- The AKS module names its node pools `system` and `user`.

## How the Terraform applies it

You pass every primary resource name in. Names the code derives from yours are
described in each module's README. `scripts/check_names.py` checks the names in
this repository's Azure test kits and workflows. Nothing checks the names you
pass in your own deployment.
