# Microsoft recommendations

One page per service: what Microsoft recommends, and what this repository does
about it, including what it does not cover.

| Service | Table | Source register |
| --- | --- | --- |
| Virtual Network | [vnet.md](vnet.md) | [vnet.yaml](vnet.yaml) |
| Container Registry | [acr.md](acr.md) | [acr.yaml](acr.yaml) |
| Kubernetes Service | [aks.md](aks.md) | [aks.yaml](aks.yaml) |
| Database for PostgreSQL | [postgresql.md](postgresql.md) | [postgresql.yaml](postgresql.yaml) |
| Event Hubs | [event-hubs.md](event-hubs.md) | [event-hubs.yaml](event-hubs.yaml) |
| Key Vault | [key-vault.md](key-vault.md) | [key-vault.yaml](key-vault.yaml) |

Edit the YAML, then run `python scripts/check_recommendations.py --write`. CI
fails when a table does not match its register. The check cannot find a
recommendation that was never copied, so compare the rows with the source page
when the [weekly guidance check](../../scripts/check_guidance_changes.py)
reports a change.
