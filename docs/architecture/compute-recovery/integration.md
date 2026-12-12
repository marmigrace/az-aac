# Shared integration for compute and recovery

Keep this candidate separate from the other batches.
Apply these changes once to the combined branch after reconciling the current register keys.
Keep the existing approval records, pending exclusions, test groups, proof, priorities and workflow settings unchanged.

## Register changes for the coordinator

Register the five rows below together. All use `maturity: guidance`. A candidate example has no Azure proof.
In `architecture/pattern-catalogue.yaml`, match `name` exactly. Set `pattern_doc` to
`architecture/patterns/<domain>/<name>.md` and `terraform_root` to `infra/terraform/examples/<slug>` for the first four.
Leave the Site Recovery root null. For all three compute entries, including Container Instances, set `needs` to `networking-vnet-standard` and `security-managedidentity-userassigned`.
Both recovery entries depend on `compute-vm-standard`. They require separate source decisions.

| Domain | Name | Standard slug | Main inputs for `you_supply` |
| --- | --- | --- | --- |
| compute | compute-vm-standard | virtual-machines | Private interface, subnet, zone, image version, size, identity and named SSH key |
| compute | compute-vmss-standard | vm-scale-sets | Subnet, zones, image, key, identity, capacity bounds, health endpoint and drain procedure |
| containers | containers-containerinstances-standard | container-instances | Delegated subnet, outbound NAT, private registry variant, identity, digest and review references |
| management | management-backup-standard | backup | Standalone VM, existing same-region Recovery Services vault, retention and UTC start |
| management | management-siterecovery-standard | site-recovery | Zonal decision, separate eligible source, independent protection, cache, isolated network and return authority |

In `notes`, keep existing warnings. Flag the registry and provider decisions for Container Instances.
Exclude VM-level Backup on the zonally replicated source in this design. Preserve aliases and priorities.
In `architecture/resource-coverage.yaml`, match `standard: architecture/standards/<slug>.yaml`.
Add the same pattern path to `patterns`, set `runbook: architecture/runbooks/<slug>-operations.md` and, for the first four,
`module: infra/terraform/modules/<domain>/<slug>`. Do not set `kit` or `azure_proof`.

## Requirement evidence

In each standard YAML, append the pattern and runbook paths to `requirements[].proven_by` for each primary ID.
These references show the design or the remaining work. They cannot establish operating effectiveness.
For the 26 settings below, also set `set_by` to the module directory and append its named test file under `tests/`.
Keep the exact limits of each claim in the inheritance table. A partial implementation still needs the external checks.
Keep existing wording, exceptions, sources, aliases, approval history and review dates.

| Prefix | Suffixes with module settings | Module test | Additional scoped OPA evidence |
| --- | --- | --- | --- |
| VM-STD | 003, 004, 006, 007, 014, 016 | requirements.tftest.hcl | VM_STD_003 |
| VMSS-STD | 001, 003, 005, 006, 007, 009, 010, 012, 015 | requirements.tftest.hcl | VMSS_STD_006 |
| ACI-STD | 002, 004, 005, 006, 008, 013, 014, 016 | requirements.tftest.hcl | ACI_STD_004 |
| BAK-STD | 001, 008, 009 | backup.tftest.hcl | BAK_STD_017 |
| ASR-STD | None | No module | None |

For the four named OPA checks, add `infra/policy-as-code/opa/<slug>/<name>.rego` and its `_test.rego` companion to the matching ID's evidence.
The Backup rule limits retention reduction and destructive changes. It cannot verify an operator's authority.
Keep the checks scoped to the appropriate standalone plans, separate from the shared guardrails.

## Guardrail gaps

In `architecture/standards/all-resources/coverage.yaml`, add `services.<domain>/<slug>.GR-00[1-3]` for the four modules.
Use `status: none` and record the following gaps. No matching Checkov or Azure Policy implementation accompanies any of these twelve entries.
The four explicitly invoked OPA checks cover individual requirements. There is no aligned three-tool suite for any row.

| Module | GR-001 network | GR-002 encryption and transport | GR-003 cost and ownership tags |
| --- | --- | --- | --- |
| virtual-machines | Inspect effective rules, routes, NAT and attached interfaces | OPA checks host encryption. Verify disks and guest protocols | Verify values on VM, existing interface and new disk at creation |
| vm-scale-sets | Inspect worker access, effective routes and egress | OPA checks model host encryption. Inspect workers and transports | Inspect new workers, interfaces and disks |
| container-instances | OPA checks private address type. Check delegation, NAT, pull and access | Verify TLS on image and application paths | Check group values and external charges |
| backup | Inspect vault, staging and restore access | Check vault, staging and restored disk encryption | Policy and binding lack tag arguments. Reconcile source, vault, snapshot and restore costs |

Site Recovery has no module row. Check replication, cache and drill network access, keys, encryption and cost attribution before choosing a topology.

## Sources and generated material

1. Merge [the citation list](source-proposals.csv) by URL into `sources/registry.yaml`.
   Group rows by `register_url`, append distinct `cited_in` paths and create each missing candidate once.
   Reconcile locale and fragment variants against existing pages. Keep approval fields unchanged.
   The source notes in each pattern and its `sources/claims/` file record the evidence and limitations.
2. Link patterns from `architecture/patterns/{compute,containers,management}/README.md` and runbooks from `architecture/runbooks/README.md`.
   Check adjacent descriptions for obsolete statements about missing modules. Keep open operational gaps visible.
3. Run `python3 scripts/check_resource_standards.py --write`, `python3 scripts/check_resource_coverage.py --write` and
   `python3 scripts/check_pattern_catalogue.py --write`. Inspect the five standard pages, `README.md`, `COVERAGE.md`,
   `assets/coverage/{by-domain,summary}-{dark,light}.svg` and `architecture/pattern-catalogue.md`. Generate once from the combined registers.
4. Rerun the [offline checks](validation.md) against the combined revision. A separate reviewer must compare the five patterns,
   four modules and four associated runbooks with the exact standard wording before any acceptance in `scripts/requirements_reviewed.json`.
   Review the Site Recovery procedure separately. It has no module to trigger the traceability check.
   Keep the existing pending lists and acceptance workflow unchanged.

## Later work under separate authority

- Review each [GET mapping](as-built/) against a redacted real response. Only then propose `infra/tests/azure/<slug>/as-built.yaml`
  alongside a dedicated isolated kit with a safe cleanup boundary. Keep `SERVICES` in `infra/tests/azure/lib.sh` unchanged until those kits are ready.
  Compare the Backup binding, vault and job separately. Do not place protected resources in a generic destroy loop.
- Leave `infra/terraform/environments/reference-landing-zone/` unchanged. If an owner requests composition, pass reviewed external network
  and identity IDs at that root. Pass only a verified standalone VM ID into Backup. Never combine the two protection exercises on that VM.
- Keep live outcomes, source approvals, as-built history, release status and review decisions separate from this proposal.
