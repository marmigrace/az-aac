# Requirement trace

Each service uses its primary standard. Tests below check selected settings only. An assertion about an input or a policy document cannot verify a live control. Azure evidence is outstanding for every row.

## Hybrid connectivity (incl. ExpressRoute)

Use `infra/terraform/modules/networking/hybrid-connectivity`, `infra/terraform/modules/networking/hybrid-connectivity/tests/baseline.tftest.hcl` and `architecture/runbooks/hybrid-connectivity.md`.

| Primary ID | Pattern | Configuration or test | Procedure |
| --- | --- | --- | --- |
| HYC-STD-001 | Inherited | `HYC_STD_001_no_dynamic_exchange` | Prerequisites |
| HYC-STD-002 | Inherited | Operator or conditional check | Prerequisites |
| HYC-STD-003 | Not applicable | Operator or conditional check | Isolate a path |
| HYC-STD-004 | Inherited | Operator or conditional check | Prerequisites |
| HYC-STD-005 | Inherited | Operator or conditional check | Isolate a path |
| HYC-STD-006 | Inherited | Operator or conditional check | Isolate a path |
| HYC-STD-007 | Inherited | Operator or conditional check | Isolate a path |
| HYC-STD-008 | Inherited | `HYC_STD_008_both_instances` | Inspect the gateway |
| HYC-STD-009 | Inherited | `HYC_STD_009_selected_size` | Isolate a path |
| HYC-STD-010 | Inherited | Operator or conditional check | Isolate a path |
| HYC-STD-011 | Inherited | Operator or conditional check | Inspect the gateway |
| HYC-STD-012 | Inherited | Operator or conditional check | Prerequisites, Inspect the gateway |
| HYC-STD-013 | Inherited | Operator or conditional check | Inspect the gateway |
| HYC-STD-014 | Inherited | Operator or conditional check | Prerequisites |
| HYC-STD-015 | Inherited | Operator or conditional check | Isolate a path |

## Edge traffic management

Use `infra/terraform/modules/networking/edge-traffic-management`, `infra/terraform/modules/networking/edge-traffic-management/tests/baseline.tftest.hcl` and `architecture/runbooks/edge-traffic-management.md`.

| Primary ID | Pattern | Configuration or test | Procedure |
| --- | --- | --- | --- |
| EDGE-STD-001 | Inherited | Operator or conditional check | Prerequisites |
| EDGE-STD-002 | Not applicable | Operator or conditional check | Check each site |
| EDGE-STD-003 | Not applicable | Operator or conditional check | Check each site |
| EDGE-STD-004 | Not applicable | Operator or conditional check | Check each site |
| EDGE-STD-005 | Inherited | Operator or conditional check | Prerequisites |
| EDGE-STD-006 | Not applicable | Operator or conditional check | Check each site |
| EDGE-STD-007 | Inherited | Operator or conditional check | Check each site |
| EDGE-STD-008 | Inherited | `EDGE_STD_008_https_readiness`, `EDGE_STD_008_probe_window`, `EDGE_STD_008_no_probe_bypass`, `EDGE_STD_008_dns_label_limit` | Check each site |
| EDGE-STD-009 | Inherited | `EDGE_STD_009_priority_failover` | Rehearse failover |
| EDGE-STD-010 | Inherited | Operator or conditional check | Rehearse failover |
| EDGE-STD-011 | Inherited | Operator or conditional check | Check each site |
| EDGE-STD-012 | Not applicable | Operator or conditional check | Check each site |
| EDGE-STD-013 | Not applicable | Operator or conditional check | Check each site |
| EDGE-STD-014 | Inherited | Operator or conditional check | Prerequisites |
| EDGE-STD-015 | Inherited | Operator or conditional check | Rehearse failover |

## Virtual Desktop

Use `infra/terraform/modules/compute/virtual-desktop`, `infra/terraform/modules/compute/virtual-desktop/tests/baseline.tftest.hcl` and `architecture/runbooks/virtual-desktop.md`.

| Primary ID | Pattern | Configuration or test | Procedure |
| --- | --- | --- | --- |
| AVD-STD-001 | Inherited | Operator or conditional check | Verify login |
| AVD-STD-002 | Inherited | Operator or conditional check | Verify login |
| AVD-STD-003 | Inherited | Operator or conditional check | Verify login |
| AVD-STD-004 | Inherited | Operator or conditional check | Verify login |
| AVD-STD-005 | Inherited | Operator or conditional check | Prerequisites |
| AVD-STD-006 | Inherited | `AVD_STD_006_one_host_down`, `AVD_STD_006_one_session` | Drain a host |
| AVD-STD-007 | Inherited | Operator or conditional check | Restore a profile |
| AVD-STD-008 | Inherited | Operator or conditional check | Verify login |
| AVD-STD-009 | Inherited | Operator or conditional check | Prerequisites |
| AVD-STD-010 | Inherited | Operator or conditional check | Prerequisites |
| AVD-STD-011 | Inherited | Operator or conditional check | Drain a host |
| AVD-STD-012 | Inherited | `AVD_STD_012_explicit_start_control` | Prerequisites |

## Microsoft Foundry

Use `infra/terraform/modules/ai/microsoft-foundry`, `infra/terraform/modules/ai/microsoft-foundry/tests/baseline.tftest.hcl` and `architecture/runbooks/microsoft-foundry.md`.

| Primary ID | Pattern | Configuration or test | Procedure |
| --- | --- | --- | --- |
| FND-STD-001 | Inherited | `FND_STD_001_private_account` | Check isolation |
| FND-STD-002 | Not applicable | Operator or conditional check | Prerequisites |
| FND-STD-003 | Inherited | `FND_STD_003_project_scope` | Check isolation |
| FND-STD-004 | Inherited | `FND_STD_004_identity` | Check isolation |
| FND-STD-005 | Inherited | Operator or conditional check | Prerequisites |
| FND-STD-006 | Inherited | `FND_STD_006_minimum_capacity` | Control inference |
| FND-STD-007 | Inherited | Operator or conditional check | Check isolation |
| FND-STD-008 | Inherited | Operator or conditional check | Control inference |
| FND-STD-009 | Inherited | Operator or conditional check | Control inference |
| FND-STD-010 | Inherited | `FND_STD_010_pin_version` | Control inference |
| FND-STD-011 | Inherited | `FND_STD_011_safety` checks the policy reference. The owner approves the change. | Control inference |
| FND-STD-012 | Inherited | `FND_STD_012_no_deployment` checks the default only. The cost owner must attribute usage per consumer. | Control inference |

## AI Search

Use `infra/terraform/modules/ai/ai-search`, `infra/terraform/modules/ai/ai-search/tests/baseline.tftest.hcl` and `architecture/runbooks/ai-search.md`.

| Primary ID | Pattern | Configuration or test | Procedure |
| --- | --- | --- | --- |
| SEA-STD-001 | Inherited | `SEA_STD_001_no_public_bypass` | Check access |
| SEA-STD-002 | Not applicable | Operator or conditional check | Prerequisites |
| SEA-STD-003 | Inherited | `SEA_STD_003_entra_only` | Check access |
| SEA-STD-004 | Inherited | `SEA_STD_004_keys_off` | Check access |
| SEA-STD-005 | Inherited | Operator or conditional check | Check access |
| SEA-STD-006 | Inherited | Operator or conditional check | Prerequisites |
| SEA-STD-007 | Inherited | `SEA_STD_007_upper_bound`, `SEA_STD_007_lab_floor` | Check capacity |
| SEA-STD-008 | Inherited | Operator or conditional check | Rebuild an index |
| SEA-STD-009 | Inherited | Operator or conditional check | Check capacity |
| SEA-STD-010 | Inherited | Operator or conditional check | Check access |
| SEA-STD-011 | Inherited | Operator or conditional check | Prerequisites |
| SEA-STD-012 | Inherited | Operator or conditional check | Rebuild an index |
| SEA-STD-013 | Inherited | Operator or conditional check | Check capacity |

## AI gateway

Use `infra/terraform/modules/ai/ai-gateway`, `infra/terraform/modules/ai/ai-gateway/tests/baseline.tftest.hcl` and `architecture/runbooks/ai-gateway.md`.

| Primary ID | Pattern | Configuration or test | Procedure |
| --- | --- | --- | --- |
| AIG-STD-001 | Inherited | `AIG_STD_001_existing_parent` checks attachment only. Verify direct backend denial separately. | Verify identity and routing |
| AIG-STD-002 | Inherited | `AIG_STD_002_one_caller` | Verify identity and routing |
| AIG-STD-003 | Inherited | `AIG_STD_003_backend_identity` | Verify identity and routing |
| AIG-STD-004 | Inherited | `AIG_STD_004_no_body_capture` | Check usage and failures |
| AIG-STD-005 | Inherited | `AIG_STD_005_single_route` | Verify identity and routing |
| AIG-STD-006 | Inherited | Operator or conditional check | Prerequisites |
| AIG-STD-007 | Inherited | `AIG_STD_007_usage` checks the admission metric. Correlate latency, errors and client usage separately. | Check usage and failures |
| AIG-STD-008 | Inherited | `AIG_STD_008_inherit_every_section` | Verify identity and routing |
| AIG-STD-009 | Inherited | Operator or conditional check | Prerequisites |
| AIG-STD-010 | Inherited | Operator or conditional check | Verify identity and routing |
| AIG-STD-011 | Inherited | `AIG_STD_011_minimum_limit` | Check usage and failures |
| AIG-STD-012 | Inherited | Operator or conditional check | Check usage and failures |
