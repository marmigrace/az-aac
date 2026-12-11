# Azure test kit prices by region

This page prices what each [Azure test kit](README.md) builds, in East US and eight
other regions, from the Azure Retail Prices API. It answers
[issue 45](https://github.com/marmigrace/az-aac/issues/45). It is a recommendation
for the owner. It changes no setting, and `config.sh` still sets the default region.

**Prices change.** Every figure below was read on 11 December 2026 (query time
2026-12-11T10:16Z UTC) and is a retail list price in US dollars. It
is not a bill. Run the queries again before you rely on a number, and after Azure
changes a SKU.

## Summary

- East US is already the cheapest region, or tied for cheapest, for every kit. No
  kit saves any money by moving off East US to a region that was priced.
- Seven of the nine kits cost the same in all nine regions. Two kits, PostgreSQL
  and Kubernetes Service, cost less in East US, East US 2 and West US 2 than
  anywhere else. Against the dearest regions (Southeast Asia and Australia East)
  the gap is US$0.044 a run for Kubernetes Service and US$0.022 for PostgreSQL.
- The Container Registry kit is the dearest of the nine at about US$1.67 a run,
  because Premium is charged by the day. Its price is the same in every region.
- The price API does not say whether a SKU can be created in a region.
  **Nothing here shows a SKU is available anywhere.** PostgreSQL provisioning is
  restricted in East US for the test subscription, so the PostgreSQL kit needs a
  different region whatever the price. Check availability with Azure before any
  run (see [Check availability first](#check-availability-first)).

## What was priced

The nine regions are the ones `config.sh` lists in `region_code`. That is the only
list of regions the kits accept, and the kits refuse any other. The issue asks for
regions that are allowed for the test subscription. This work did not read the
subscription, so it could not check which of the nine the subscription allows.
The owner supplies that list.

Per kit, from each kit's README, tfvars file and service script:

| Kit | What costs money | Priced here |
| --- | --- | --- |
| virtual-network | Nothing. A virtual network, subnet and security group have no price | Nothing to price |
| hub-spoke-platform | Three virtual networks and four peerings. Azure charges for data crossing a peering and the test sends none | Nothing to price. The peering data price is per GB, the same in every region, and unused |
| managed-identity | Nothing. Microsoft Learn says a managed identity has no extra cost | Nothing to price |
| log-analytics-workspace | Data taken in and kept. The test sends none | Ingestion price shown for information, not used |
| key-vault | One Standard vault with no operations, one private endpoint, one private DNS zone | Private endpoint and DNS zone |
| event-hubs | One Standard namespace with 1 throughput unit, one private endpoint, one private DNS zone. No events sent | Throughput unit, private endpoint, DNS zone |
| container-registry | One Premium registry, charged per day | One day of Premium |
| postgresql-flexible-server | One `GP_Standard_D2ds_v5` server (2 vCore) with 32 GiB storage, one private endpoint, one private DNS zone | Compute, storage, endpoint, DNS zone |
| kubernetes-service | Standard tier cluster, 5 nodes of `Standard_D2as_v4` (3 system, 2 user), a Standard load balancer and public IP, a private endpoint and a private DNS zone | Nodes, Standard tier, public IP, load balancer, endpoint, DNS zone |

The issue says six proven kits. The test folder now holds nine kits, and each has
run evidence, so all nine are priced.

## Unit prices by region

Each cell is one API retail price in US dollars, for the unit in the column
heading. The queries are in the [raw excerpt](#raw-excerpt-of-the-queries).

| Region | Event Hubs Standard throughput unit (per hour) | Container Registry Premium (per day) | AKS Standard tier (per cluster hour) | `D2as v4` Linux VM (per hour) | PostgreSQL `D2ds v5` (2 vCore, per hour) | PostgreSQL storage (per GB month) | Standard static public IP (per hour) | Log Analytics ingestion above the 5 GB free (per GB) | Key Vault Standard operations (per 10K) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| East US | 0.03 | 1.6666 | 0.1 | 0.096 | 0.178 | 0.115 | 0.005 | 2.3 | 0.03 |
| East US 2 | 0.03 | 1.6666 | 0.1 | 0.096 | 0.178 | 0.115 | 0.005 | 2.76 | 0.03 |
| West US 2 | 0.03 | 1.6666 | 0.1 | 0.096 | 0.178 | 0.115 | 0.005 | 2.3 | 0.03 |
| Central US | 0.03 | 1.6666 | 0.1 | 0.108 | 0.201 | 0.13 | 0.005 | 2.76 | 0.03 |
| West Europe | 0.03 | 1.6666 | 0.1 | 0.115 | 0.212 | 0.1369 | 0.005 | 2.99 | 0.03 |
| North Europe | 0.03 | 1.6666 | 0.1 | 0.107 | 0.198 | 0.1265 | 0.005 | 2.76 | 0.03 |
| UK South | 0.03 | 1.6666 | 0.1 | 0.111 | 0.206 | 0.133 | 0.005 | 2.88 | 0.03 |
| Australia East | 0.03 | 1.6666 | 0.1 | 0.12 | 0.244 | 0.138 | 0.005 | 3.34 | 0.03 |
| Southeast Asia | 0.03 | 1.6666 | 0.1 | 0.12 | 0.244 | 0.138 | 0.005 | 2.99 | 0.03 |

Prices that did not differ by region:

- Private endpoint: US$0.01 an hour. The API lists it once, under the region
  `Global`, so it applies the same everywhere.
- Private DNS zone: US$0.50 a month. The API also lists US$0.10 a month with a
  minimum of 25 zones, which these kits do not reach. Also `Global`.
- Standard load balancer, included rules: the API lists US$0.025 an hour and a
  separate meter for the same item at US$0, both `Global`. The API does not say
  which one applies to the AKS load balancer, so the estimates count the US$0.025
  as the safe side.

## Per-run estimate

The estimate is the unit prices above times how long the resources existed. For
the run time it uses the time recorded in each kit's evidence file
(`evidence-2026-12-11.md`, written by the proof runs). Details of the sum:

- Hourly resources are charged for the whole run time, not rounded up. Azure may
  bill a part-hour as a whole hour for some meters. The
  [upper bound](#upper-bound-if-every-hourly-meter-bills-a-whole-hour) shows that case.
- The container registry is charged for one full day, because Premium is a daily
  price and the registry existed for about 5 minutes.
- Kubernetes Service counts the cluster for 22 minutes, as its evidence says. The
  other 11 minutes of the 32 minute 50 second run had no cluster.
- The PostgreSQL run uses the whole 19 minute 37 second run, which is longer than
  the roughly 15 minutes the server was up, to stay on the safe side.
- The private DNS zone is the monthly price divided by 730 hours. The 730 is an
  assumption, not something the API states.
- Left out, because the kit evidence or the API did not give a size or price:
  AKS node OS disks, PostgreSQL backup storage, Key Vault operations (the test
  makes none), Log Analytics ingestion (the test sends none), and any data
  transfer. All are small or nil for these runs, but this page has not proved
  that.
- Kit evidence quotes older estimates in Australian dollars. This page is in US
  dollars and the two are not comparable line for line.

All figures are US$ per run.

| Kit | Measured run time | East US | East US 2 | West US 2 | Central US | West Europe | North Europe | UK South | Australia East | Southeast Asia |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| virtual-network | 4 min | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| log-analytics-workspace | 5 min | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| managed-identity | 8 min | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| key-vault | 8 min 30 s | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 | 0.002 |
| event-hubs | 14 min | 0.009 | 0.009 | 0.009 | 0.009 | 0.009 | 0.009 | 0.009 | 0.009 | 0.009 |
| container-registry | 4 min 34 s | 1.67 | 1.67 | 1.67 | 1.67 | 1.67 | 1.67 | 1.67 | 1.67 | 1.67 |
| postgresql-flexible-server | 19 min 37 s | 0.063 | 0.063 | 0.063 | 0.071 | 0.075 | 0.070 | 0.073 | 0.085 | 0.085 |
| kubernetes-service | 32 min 50 s | 0.23 | 0.23 | 0.23 | 0.25 | 0.26 | 0.25 | 0.26 | 0.27 | 0.27 |
| hub-spoke-platform | 8 min | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

### Cheapest region per kit

Cheapest means the lowest estimate of the nine priced regions. When several
regions tie, all are listed. East US appears in every tie, so the saving against
East US is none.

| Kit | Cheapest allowed region by this query | Per-run estimate (US$) | East US (US$) | Saving against East US |
| --- | --- | --- | --- | --- |
| virtual-network | All nine tie | 0.00 | 0.00 | none |
| log-analytics-workspace | All nine tie | 0.00 | 0.00 | none |
| managed-identity | All nine tie | 0.00 | 0.00 | none |
| key-vault | All nine tie | 0.002 | 0.002 | none |
| event-hubs | All nine tie | 0.009 | 0.009 | none |
| container-registry | All nine tie | 1.67 | 1.67 | none |
| postgresql-flexible-server | East US, East US 2, West US 2 | 0.063 | 0.063 | none |
| kubernetes-service | East US, East US 2, West US 2 | 0.23 | 0.23 | none |
| hub-spoke-platform | All nine tie | 0.00 | 0.00 | none |

### Cost of choosing the dearest region

This shows the most a run can lose by picking the wrong region among the nine.

| Kit | Dearest region | Per-run estimate there (US$) | More than East US (US$) | Australia East (US$) |
| --- | --- | --- | --- | --- |
| virtual-network | All nine tie | 0.00 | none | 0.00 |
| log-analytics-workspace | All nine tie | 0.00 | none | 0.00 |
| managed-identity | All nine tie | 0.00 | none | 0.00 |
| key-vault | All nine tie | 0.002 | none | 0.002 |
| event-hubs | All nine tie | 0.009 | none | 0.009 |
| container-registry | All nine tie | 1.67 | none | 1.67 |
| postgresql-flexible-server | Australia East, Southeast Asia | 0.085 | 0.022 | 0.085 |
| kubernetes-service | Australia East, Southeast Asia | 0.27 | 0.044 | 0.27 |
| hub-spoke-platform | All nine tie | 0.00 | none | 0.00 |

### Upper bound if every hourly meter bills a whole hour

This is one full hour of every hourly meter (and the same one day for the
registry), in US$. It shows how much the rounding assumption could add. It is
not a prediction.

| Kit | East US | Australia East |
| --- | --- | --- |
| virtual-network | 0.00 | 0.00 |
| log-analytics-workspace | 0.00 | 0.00 |
| managed-identity | 0.00 | 0.00 |
| key-vault | 0.011 | 0.011 |
| event-hubs | 0.041 | 0.041 |
| container-registry | 1.67 | 1.67 |
| postgresql-flexible-server | 0.19 | 0.26 |
| kubernetes-service | 0.62 | 0.74 |
| hub-spoke-platform | 0.00 | 0.00 |

## Check availability first

The price API gives a price. It does not say whether the subscription can
create the SKU in that region. A priced row is **not** evidence of availability. Before any run in a region, check with Azure, for example:

```sh
az postgres flexible-server list-skus --location "<region>" --output table
az vm list-skus --location "<region>" --size Standard_D2as_v4 --output table
```

This page did not check whether Azure has a list-skus command for Event Hubs or
Container Registry, so confirm those in the portal or with a trial deployment.
Also check the vCPU quota the Kubernetes Service kit already names: 10 spare
regional vCPUs and 10 spare `DASv4` family vCPUs.

The PostgreSQL kit passed in Australia East because provisioning is restricted in
East US for the test subscription (see its
[evidence](postgresql-flexible-server/evidence-2026-12-11.md)). The cheapest
non-restricted region for that kit is East US 2 or West US 2, which tie at
the East US price, if Azure lets the subscription create the server there. That
is untested.

## Recommendation

The decision is the owner's. This is the recommendation, in the words of the
issue: whether the default stays or the rule changes, and whether one region for
all kits is worth more than the cheapest per kit.

**Keep East US as the default. Do not adopt a rule of the cheapest region per
kit.**

- No priced region is cheaper than East US for any kit, so a per-kit rule would
  move nothing to save money. It would add a choice to every run and to every
  name, since resource names carry the region code.
- When a kit cannot run in East US (PostgreSQL today), use the cheapest priced
  region the subscription allows and Azure confirms. By this query that is East
  US 2 or West US 2, tied at the East US price. Keep Australia East only if those
  two fail the availability check. It costs about US$0.022 more per PostgreSQL run.
- Do not use one region for all kits for price reasons. Seven kits cost the
  same everywhere, and the other two cost the same in three regions. The reason to
  pick one region would be fewer exceptions, not savings. East US 2 ties East
  US on every kit, so it is the candidate for a single region, if Azure confirms
  every SKU there.

Suggested rule, for the owner to accept, change or reject:

1. The default region is East US.
2. A kit may run in another region only when East US is restricted for it, or
   Azure refuses the SKU there. It then uses the cheapest region in this page's
   table that Azure confirms with `list-skus`.
3. Run the [queries](#raw-excerpt-of-the-queries) again, and update this page,
   when a kit changes its SKU or size, and at least once every quarter.

Cost of being wrong: the dearest of the nine regions adds at most US$0.044 to a
Kubernetes Service run and US$0.022 to a PostgreSQL run, and nothing to the other
seven kits. At one run a week that is about US$2.30 a year for Kubernetes Service.
Even a rule that never picked the cheapest region would be cheap to be wrong
about. The bigger cost is a kit left running: the Kubernetes Service kit costs
about US$0.62 an hour (the upper bound above) while the cluster exists, and the Container Registry kit
charges a full day's Premium whatever the run time. Teardown matters more than
region.

## What is not verified

- Availability of any SKU in any region. Not read, and not shown by the price API.
- Which of the nine regions the test subscription allows. Not read. `config.sh` is
  the only list used.
- Billed cost. No bill was read. Retail list prices exclude any agreement
  discount, tax or currency conversion.
- The estimates leave out the items listed under
  [Per-run estimate](#per-run-estimate), and assume 730 hours in a month.
- The AKS load balancer charge (US$0 or US$0.025 an hour) and the node OS disk
  price were not resolved.
- The filters use fields beyond the ones the
  [API page](https://learn.microsoft.com/rest/api/cost-management/retail-prices/azure-retail-prices)
  lists as filterable (`type`, `tierMinimumUnits`). The API accepted them and the
  counts below show what came back.
- Run times come from one proof run per kit, not an average.

## Raw excerpt of the queries

Fetched from `https://prices.azure.com/api/retail/prices` with
`currencyCode=USD` and no sign-in. Each regional filter was run once per region,
with the region's Azure Resource Manager name in place of `<region code>`, and the
API followed to its last page. The excerpt shows each filter, how many items came
back for each region (the count), and the prices in the form
`[retailPrice, unitOfMeasure, tierMinimumUnits]`. No secrets, tokens or
identifiers are in it.

```json
{
  "queried_utc": "2026-12-11T10:16Z",
  "currency": "USD",
  "endpoint": "https://prices.azure.com/api/retail/prices",
  "regional_filters_one_per_region": {
    "eventhubs_tu": {"filter": "armRegionName eq '<region code>' and serviceName eq 'Event Hubs' and skuName eq 'Standard' and meterName eq 'Standard Throughput Unit' and type eq 'Consumption'", "items_returned_by_region": {"East US": 1, "East US 2": 1, "West US 2": 1, "Central US": 1, "West Europe": 1, "North Europe": 1, "UK South": 1, "Australia East": 1, "Southeast Asia": 1}, "retailPrice_by_region": {"East US": [[0.03, "1 Hour", 0.0]], "East US 2": [[0.03, "1 Hour", 0.0]], "West US 2": [[0.03, "1 Hour", 0.0]], "Central US": [[0.03, "1 Hour", 0.0]], "West Europe": [[0.03, "1 Hour", 0.0]], "North Europe": [[0.03, "1 Hour", 0.0]], "UK South": [[0.03, "1 Hour", 0.0]], "Australia East": [[0.03, "1 Hour", 0.0]], "Southeast Asia": [[0.03, "1 Hour", 0.0]]}},
    "acr_premium_day": {"filter": "armRegionName eq '<region code>' and serviceName eq 'Container Registry' and skuName eq 'Premium' and meterName eq 'Premium Registry Unit' and type eq 'Consumption'", "items_returned_by_region": {"East US": 1, "East US 2": 1, "West US 2": 1, "Central US": 1, "West Europe": 1, "North Europe": 1, "UK South": 1, "Australia East": 1, "Southeast Asia": 1}, "retailPrice_by_region": {"East US": [[1.6666, "1/Day", 0.0]], "East US 2": [[1.6666, "1/Day", 0.0]], "West US 2": [[1.6666, "1/Day", 0.0]], "Central US": [[1.6666, "1/Day", 0.0]], "West Europe": [[1.6666, "1/Day", 0.0]], "North Europe": [[1.6666, "1/Day", 0.0]], "UK South": [[1.6666, "1/Day", 0.0]], "Australia East": [[1.6666, "1/Day", 0.0]], "Southeast Asia": [[1.6666, "1/Day", 0.0]]}},
    "aks_standard_sla": {"filter": "armRegionName eq '<region code>' and serviceName eq 'Azure Kubernetes Service' and skuName eq 'Standard' and meterName eq 'Standard Uptime SLA' and type eq 'Consumption'", "items_returned_by_region": {"East US": 1, "East US 2": 1, "West US 2": 1, "Central US": 1, "West Europe": 1, "North Europe": 1, "UK South": 1, "Australia East": 1, "Southeast Asia": 1}, "retailPrice_by_region": {"East US": [[0.1, "1 Hour", 0.0]], "East US 2": [[0.1, "1 Hour", 0.0]], "West US 2": [[0.1, "1 Hour", 0.0]], "Central US": [[0.1, "1 Hour", 0.0]], "West Europe": [[0.1, "1 Hour", 0.0]], "North Europe": [[0.1, "1 Hour", 0.0]], "UK South": [[0.1, "1 Hour", 0.0]], "Australia East": [[0.1, "1 Hour", 0.0]], "Southeast Asia": [[0.1, "1 Hour", 0.0]]}},
    "vm_d2as_v4_linux": {"filter": "armRegionName eq '<region code>' and serviceName eq 'Virtual Machines' and productName eq 'Virtual Machines Dasv4 Series' and skuName eq 'D2as v4' and type eq 'Consumption'", "items_returned_by_region": {"East US": 1, "East US 2": 1, "West US 2": 1, "Central US": 1, "West Europe": 1, "North Europe": 1, "UK South": 1, "Australia East": 1, "Southeast Asia": 1}, "retailPrice_by_region": {"East US": [[0.096, "1 Hour", 0.0]], "East US 2": [[0.096, "1 Hour", 0.0]], "West US 2": [[0.096, "1 Hour", 0.0]], "Central US": [[0.108, "1 Hour", 0.0]], "West Europe": [[0.115, "1 Hour", 0.0]], "North Europe": [[0.107, "1 Hour", 0.0]], "UK South": [[0.111, "1 Hour", 0.0]], "Australia East": [[0.12, "1 Hour", 0.0]], "Southeast Asia": [[0.12, "1 Hour", 0.0]]}},
    "pip_standard_static": {"filter": "armRegionName eq '<region code>' and serviceName eq 'Virtual Network' and skuName eq 'Standard' and meterName eq 'Standard IPv4 Static Public IP' and type eq 'Consumption'", "items_returned_by_region": {"East US": 1, "East US 2": 1, "West US 2": 1, "Central US": 1, "West Europe": 1, "North Europe": 1, "UK South": 1, "Australia East": 1, "Southeast Asia": 1}, "retailPrice_by_region": {"East US": [[0.005, "1 Hour", 0.0]], "East US 2": [[0.005, "1 Hour", 0.0]], "West US 2": [[0.005, "1 Hour", 0.0]], "Central US": [[0.005, "1 Hour", 0.0]], "West Europe": [[0.005, "1 Hour", 0.0]], "North Europe": [[0.005, "1 Hour", 0.0]], "UK South": [[0.005, "1 Hour", 0.0]], "Australia East": [[0.005, "1 Hour", 0.0]], "Southeast Asia": [[0.005, "1 Hour", 0.0]]}},
    "pg_ddsv5_2vcore": {"filter": "armRegionName eq '<region code>' and serviceName eq 'Azure Database for PostgreSQL' and productName eq 'Azure Database for PostgreSQL Flexible Server General Purpose Ddsv5 Series Compute' and skuName eq '2 vCore' and type eq 'Consumption'", "items_returned_by_region": {"East US": 1, "East US 2": 1, "West US 2": 1, "Central US": 1, "West Europe": 1, "North Europe": 1, "UK South": 1, "Australia East": 1, "Southeast Asia": 1}, "retailPrice_by_region": {"East US": [[0.178, "1 Hour", 0.0]], "East US 2": [[0.178, "1 Hour", 0.0]], "West US 2": [[0.178, "1 Hour", 0.0]], "Central US": [[0.201, "1 Hour", 0.0]], "West Europe": [[0.212, "1 Hour", 0.0]], "North Europe": [[0.198, "1 Hour", 0.0]], "UK South": [[0.206, "1 Hour", 0.0]], "Australia East": [[0.244, "1 Hour", 0.0]], "Southeast Asia": [[0.244, "1 Hour", 0.0]]}},
    "pg_storage_gb_month": {"filter": "armRegionName eq '<region code>' and serviceName eq 'Azure Database for PostgreSQL' and productName eq 'Azure Database for PostgreSQL Flex Server Storage' and skuName eq 'Storage' and meterName eq 'Storage Data Stored'", "items_returned_by_region": {"East US": 1, "East US 2": 1, "West US 2": 1, "Central US": 1, "West Europe": 1, "North Europe": 1, "UK South": 1, "Australia East": 1, "Southeast Asia": 1}, "retailPrice_by_region": {"East US": [[0.115, "1 GB/Month", 0.0]], "East US 2": [[0.115, "1 GB/Month", 0.0]], "West US 2": [[0.115, "1 GB/Month", 0.0]], "Central US": [[0.13, "1 GB/Month", 0.0]], "West Europe": [[0.1369, "1 GB/Month", 0.0]], "North Europe": [[0.1265, "1 GB/Month", 0.0]], "UK South": [[0.133, "1 GB/Month", 0.0]], "Australia East": [[0.138, "1 GB/Month", 0.0]], "Southeast Asia": [[0.138, "1 GB/Month", 0.0]]}},
    "kv_standard_ops": {"filter": "armRegionName eq '<region code>' and serviceName eq 'Key Vault' and productName eq 'Key Vault' and skuName eq 'Standard' and meterName eq 'Operations'", "items_returned_by_region": {"East US": 1, "East US 2": 1, "West US 2": 1, "Central US": 1, "West Europe": 1, "North Europe": 1, "UK South": 1, "Australia East": 1, "Southeast Asia": 1}, "retailPrice_by_region": {"East US": [[0.03, "10K", 0.0]], "East US 2": [[0.03, "10K", 0.0]], "West US 2": [[0.03, "10K", 0.0]], "Central US": [[0.03, "10K", 0.0]], "West Europe": [[0.03, "10K", 0.0]], "North Europe": [[0.03, "10K", 0.0]], "UK South": [[0.03, "10K", 0.0]], "Australia East": [[0.03, "10K", 0.0]], "Southeast Asia": [[0.03, "10K", 0.0]]}},
    "law_ingestion": {"filter": "armRegionName eq '<region code>' and serviceName eq 'Log Analytics' and skuName eq 'Analytics Logs' and meterName eq 'Analytics Logs Data Ingestion' and type eq 'Consumption'", "items_returned_by_region": {"East US": 2, "East US 2": 2, "West US 2": 2, "Central US": 2, "West Europe": 2, "North Europe": 2, "UK South": 2, "Australia East": 2, "Southeast Asia": 2}, "retailPrice_by_region": {"East US": [[0.0, "1 GB", 0.0], [2.3, "1 GB", 5.0]], "East US 2": [[0.0, "1 GB", 0.0], [2.76, "1 GB", 5.0]], "West US 2": [[0.0, "1 GB", 0.0], [2.3, "1 GB", 5.0]], "Central US": [[0.0, "1 GB", 0.0], [2.76, "1 GB", 5.0]], "West Europe": [[0.0, "1 GB", 0.0], [2.99, "1 GB", 5.0]], "North Europe": [[0.0, "1 GB", 0.0], [2.76, "1 GB", 5.0]], "UK South": [[0.0, "1 GB", 0.0], [2.88, "1 GB", 5.0]], "Australia East": [[0.0, "1 GB", 0.0], [3.34, "1 GB", 5.0]], "Southeast Asia": [[0.0, "1 GB", 0.0], [2.99, "1 GB", 5.0]]}}
  },
  "global_filters": {
    "private_endpoint": {"filter": "armRegionName eq 'Global' and serviceName eq 'Virtual Network' and productName eq 'Virtual Network Private Link' and meterName eq 'Standard Private Endpoint'", "items_returned": 1, "retailPrice": [[0.01, "1 Hour", 0.0]]},
    "private_dns_zone": {"filter": "serviceName eq 'Azure DNS' and productName eq 'Azure DNS' and skuName eq 'Private' and meterName eq 'Private Zone' and armRegionName eq ''", "items_returned": 2, "retailPrice": [[0.5, "1", 0.0], [0.1, "1", 25.0]]},
    "peering_intra": {"filter": "armRegionName eq 'Global' and serviceName eq 'Virtual Network' and productName eq 'Virtual Network Peering' and contains(meterName,'Intra-Region')", "items_returned": 2, "retailPrice": [[0.01, "1 GB", 0.0], [0.01, "1 GB", 0.0]]},
    "lb_included_rules": {"filter": "armRegionName eq 'Global' and serviceName eq 'Load Balancer' and meterName eq 'Standard Included LB Rules and Outbound Rules'", "items_returned": 1, "retailPrice": [[0.025, "1 Hour", 0.0]]},
    "lb_included_rules_free": {"filter": "armRegionName eq 'Global' and serviceName eq 'Load Balancer' and meterName eq 'Standard Included LB Rules and Outbound Rules - Free'", "items_returned": 1, "retailPrice": [[0.0, "1 Hour", 0.0]]}
  }
}
```
