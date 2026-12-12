# Compute and recovery integration

[PR 217](https://github.com/marmigrace/az-aac/pull/217) delivered the five service profiles and four modules.
[Issue 220](https://github.com/marmigrace/az-aac/issues/220) covers their registration. The combined registers retain all six entries from [PR 219](https://github.com/marmigrace/az-aac/pull/219).
The [validation report](validation.md) identifies the remaining registration gaps in the other batches.
The earlier standalone patches are superseded. Do not apply them again.

## Registered services

The five records in `architecture/pattern-catalogue.yaml` have `maturity: guidance`.
Each `pattern_doc` is under `architecture/patterns/<domain>/<name>.md`.
For the first four, `terraform_root` points to `infra/terraform/examples/<slug>`. Site Recovery has no Terraform root.
The three compute entries, including Container Instances, depend on `networking-vnet-standard` and `security-managedidentity-userassigned`.
Both recovery entries reference `compute-vm-standard`. They require separate source decisions.

| Domain | Name | Standard slug | Main inputs for `you_supply` |
| --- | --- | --- | --- |
| compute | compute-vm-standard | virtual-machines | Private interface, subnet, zone, image version, size, identity and named SSH key |
| compute | compute-vmss-standard | vm-scale-sets | Subnet, zones, image, key, identity, capacity bounds, health endpoint and drain procedure |
| containers | containers-containerinstances-standard | container-instances | Delegated subnet, outbound NAT, private registry variant, identity, digest and review references |
| management | management-backup-standard | backup | Standalone VM, existing same-region Recovery Services vault, retention and UTC start |
| management | management-siterecovery-standard | site-recovery | Zonal decision, separate eligible source, independent protection, cache, isolated network and return authority |

Container Instances needs registry approval and confirmation of the provider support path.
The zonally replicated source in this design cannot be the VM in the Backup example.

Each row in `architecture/resource-coverage.yaml` links the standard, pattern and operating procedure.
The four modules are under `infra/terraform/modules/<domain>/<slug>`.
The [module index](../../../infra/terraform/modules/README.md) links each module and example.
The [runbook index](../../../architecture/runbooks/README.md) links the five procedures.
No row claims a live kit or Azure proof.

## Requirement evidence

All 82 primary requirements link to a pattern and runbook through `proven_by`.
Of those, 26 also link to a named Terraform test. The modules set configuration for 21 of those requirements.
Five tests cover prerequisites for actions that remain with operators.
The standard's gap column explains what still needs checking for each setting.

| Prefix | Suffixes with `set_by` | Tests of prerequisites only | Module test | Scoped OPA evidence |
| --- | --- | --- | --- | --- |
| VM-STD | 003, 004, 007, 014, 016 | 006 | requirements.tftest.hcl | VM_STD_003 |
| VMSS-STD | 001, 003, 006, 007, 009, 010, 015 | 005, 012 | requirements.tftest.hcl | VMSS_STD_006 |
| ACI-STD | 002, 004, 005, 008, 014, 016 | 006, 013 | requirements.tftest.hcl | ACI_STD_004 |
| BAK-STD | 001, 008, 009 | None | backup.tftest.hcl | BAK_STD_017 |
| ASR-STD | None | None | No module | None |

The guest owner checks actual administrator roles. Scale set operators verify role grants and control each rollout batch.
Container operators must verify the approved pull path and check image compatibility with the group.

Each scoped check has a policy and a `_test.rego` companion in `infra/policy-as-code/opa/<slug>/`.
The Backup rule limits retention reduction and destructive changes. It cannot verify an operator's authority.
Run these checks explicitly against the corresponding standalone example plans.

## Guardrail gaps

The four module entries in `architecture/standards/all-resources/coverage.yaml` each record `status: none` for GR-001 to GR-003.
The scoped OPA checks cover individual settings. None of the twelve entries has a matching suite of Checkov, OPA and Azure Policy controls.

| Module | GR-001 network | GR-002 encryption and transport | GR-003 cost and ownership tags |
| --- | --- | --- | --- |
| virtual-machines | Inspect effective rules, routes, NAT and attached interfaces | OPA checks host encryption. Verify disks and guest protocols | Verify values on VM, existing interface and new disk at creation |
| vm-scale-sets | Inspect worker access, effective routes and egress | OPA checks model host encryption. Inspect workers and transports | Inspect new workers, interfaces and disks |
| container-instances | OPA checks private address type. Check delegation, NAT, pull and access | Verify TLS on image and application paths | Check group values and external charges |
| backup | Inspect vault, staging and restore access | Check vault, staging and restored disk encryption | Policy and binding lack tag arguments. Reconcile source, vault, snapshot and restore costs |

Site Recovery has no module row. Check replication, cache and drill network access, keys, encryption and cost attribution before choosing a topology.

## Sources, generated pages and remaining reviews

The [citation list](source-proposals.csv) records 162 file references to 95 pages.
The five service profiles and their supporting files account for 89 references. Four reference architecture evidence files add 73.
The register gained 20 candidate pages. Existing source decisions, live proof, priorities and test groups remain unchanged.

The generated catalogue, coverage pages, charts and five standard pages reflect the registered entries.
When reconciling later batches, preserve each service's records, then regenerate the shared outputs once from the combined YAML.

```sh
python3 scripts/check_resource_standards.py --write
python3 scripts/check_resource_coverage.py --write
python3 scripts/check_pattern_catalogue.py --write
python3 scripts/check.py
```

The [validation report](validation.md) identifies the five patterns, four modules and four associated runbooks awaiting independent review.
Compare each with the exact requirement wording before any acceptance. Review the Site Recovery procedure separately.
It has no module to trigger the traceability check.

## Later work under separate authority

- Review each [GET mapping](as-built/) against a redacted real response. Only then propose `infra/tests/azure/<slug>/as-built.yaml`
  alongside a dedicated isolated kit with a safe cleanup boundary. Keep `SERVICES` in `infra/tests/azure/lib.sh` unchanged until those kits are ready.
  Compare the Backup binding, vault and job separately. Do not place protected resources in a generic destroy loop.
- Leave `infra/terraform/environments/reference-landing-zone/` unchanged. If an owner requests composition, pass reviewed external network
  and identity IDs at that root. Pass only a verified standalone VM ID into Backup. Never combine the two protection exercises on that VM.
- Keep live outcomes, source approvals, as-built history, release status and review decisions separate from this integration.
