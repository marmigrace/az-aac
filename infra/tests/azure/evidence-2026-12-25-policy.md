# Azure Policy definitions evaluated by Azure, 25 December 2026

Issue #108. Scripts ran the [run sheet](policy-run-sheet.md)'s commands with Azure CLI 2.86.0, signed in as
the subscription owner. All 16
definitions behaved as intended: Azure reported the right resource Compliant and the wrong one NonCompliant.
Subscription, tenant and object IDs are not recorded.

## Runs

| Part | Services | Region | Start to finish, UTC | Scan |
| --- | --- | --- | --- | --- |
| A | Key Vault, Event Hubs | East US | 19:33 to 19:52 | 8 minutes |
| B | Container Registry | East US | 19:55 to 20:12 | 8 minutes |
| C | PostgreSQL, second attempt | Australia East | 21:08 to 21:40 | 12 minutes |
| D | Kubernetes Service | East US | 20:15 to 20:53 | 8 minutes |

Afterwards no test group, policy definition or assignment was left.
Two Key Vaults from part A stay soft-deleted for 7 days.

## Results

| Service | Definition | Right resource | Wrong resource |
| --- | --- | --- | --- |
| Key Vault | GR-001 public access | Compliant | NonCompliant |
| Key Vault | GR-003 tags | Compliant | NonCompliant |
| Key Vault | GR-005 role-based access control | Compliant | NonCompliant |
| Key Vault | GR-006 purge protection | Compliant | NonCompliant |
| Event Hubs | GR-001 network | Compliant, also its network rule set | NonCompliant, also its network rule set |
| Event Hubs | GR-002 TLS and access rules | Compliant | NonCompliant, also its extra access rule |
| Event Hubs | GR-003 tags | Compliant | NonCompliant |
| Event Hubs | GR-004 local sign-in | Compliant | NonCompliant |
| Container Registry | GR-001 public access | Compliant | NonCompliant |
| Container Registry | GR-002 administrator account | Compliant | NonCompliant |
| Container Registry | GR-003 tags | Compliant | NonCompliant |
| PostgreSQL | GR-001 public access | Compliant | NonCompliant, also its firewall rule |
| PostgreSQL | GR-002 TLS settings | Compliant on both settings | NonCompliant on `require_secure_transport` |
| PostgreSQL | GR-003 tags | Compliant | NonCompliant |
| Kubernetes Service | GR-001 private cluster | Compliant | NonCompliant |
| Kubernetes Service | GR-003 tags | Compliant | NonCompliant |

Azure does evaluate PostgreSQL server settings, which was in doubt before this run. The wrong server's
`ssl_min_protocol_version` read Compliant, as expected, because the sheet leaves that setting alone.

## The first PostgreSQL attempt

It stopped before the scan and gave no result. Azure answered `ServerIsBusy` when the CLI added the firewall rule
while creating the wrong server. Everything it made was deleted. The sheet now adds the rule afterwards and retries
while the server is busy. The second attempt met the same answer and got past it.

## Not shown

- The kits' own policy step (5c). `run.sh` did not run, and the kits' Terraform did not build these resources.
- Any role below subscription Owner.
- The cases listed in the run sheet under "What this does not test".
- The cost. The bill was not available on the day. The estimate for all four parts is about 2.40 US dollars.
