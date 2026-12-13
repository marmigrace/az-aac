---
type: resource-standard
maturity: guidance
sources_checked: 2026-12-13
review_by: 2027-06-13
---

# Event Grid standard

Generated from the YAML file beside this page by `python scripts/check_resource_standards.py --write`. Do not edit by hand.

What to meet if you provision Event Grid.

- **Level** is the MoSCoW Must or Should. To deviate from a Must you need an exception your organisation approves. To deviate from a Should you record the reason.
- The level is always this repository's judgement, not Microsoft's. There is no Could or Won't: optional advice stays in the Microsoft list.
- **Basis** says whether Microsoft recommends the outcome or it is this repository's own choice. The link is the page it rests on.
- `[your: ...]` is a value your organisation supplies.
- **Default** is the value to start from. You can override any of them. **Input** is the name a Terraform variable would use. No Terraform here reads these defaults yet. **None** means the line has no value to set, or your organisation supplies it.

## Network

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EG-STD-003 | Must | Use private endpoints for publishing or pulling wherever supported.<br>Applies when: The topic or namespace supports private endpoints. | An exposed endpoint adds an unnecessary route into the event system. | Resolve the endpoint from the intended network and confirm that the client uses its private address. | `true`<br>Input `use_private_endpoint`<br>Our choice: Restrict access to approved networks. | A GR-001 exception names the reason, compensating controls, approver and expiry or review date. | [Our choice](https://learn.microsoft.com/en-us/azure/event-grid/configure-private-endpoints-pull) |
| EG-STD-004 | Must | Disable public network access on configurable topics and namespaces.<br>Applies when: The resource offers the public access control. | A working private route alone leaves public traffic untested. | Check that public access is off and an authorised client outside the private network cannot connect. | `Disabled`<br>Input `public_network_access`<br>Our choice: Reduce exposure to unauthorised clients. | A GR-001 exception names the reason, compensating controls, approver and expiry or review date. | Our choice |
| EG-STD-005 | Must | Record an approved GR-001 exception for the public delivery path before enabling push.<br>Applies when: Event Grid pushes events to the destination. | Push delivery cannot use a private endpoint. | Check the destination, caller controls, approver and review date against the deployed route. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/event-grid/consume-private-endpoints) |

## Identity

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EG-STD-006 | Must | Use a managed identity for each supported delivery or dead-letter write.<br>Applies when: The destination supports managed identity for this operation. | A shared key can grant access beyond the intended destination. | Confirm that each destination accepts its assigned identity with only the required send or write permission. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/event-grid/managed-service-identity) |
| EG-STD-007 | Must | Authenticate webhook deliveries against the authorised sender.<br>Applies when: A webhook receives events. | An endpoint validation handshake alone cannot authenticate subsequent requests. | Confirm a valid event succeeds and an unauthorised request fails before processing. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/event-grid/security-authentication) |
| EG-STD-020 | Must | Restrict each client to its assigned publish or receive operations.<br>Applies when: An application publishes or receives events directly. | Broad permissions let clients read or inject unrelated events. | Check each client succeeds on the approved route and fails for a different topic or unassigned action. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-event-grid) |

## Encryption

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EG-STD-008 | Must | Require Transport Layer Security (TLS) 1.2 or later for event traffic. | Weak transport can expose payloads. | Check negotiated protocols on each leg against the approved baseline and reject older versions. | `1.2`<br>Input `minimum_tls_version`<br>[Microsoft](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-event-grid) | Approved exception only | [Microsoft recommends](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/azure-event-grid) |

## Resilience

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EG-STD-009 | Must | Test duplicate delivery before activating a subscriber. | Retrying a business action can create two transactions. | Deliver the same event twice and check for a single committed outcome. | None | Approved exception only | Our choice |
| EG-STD-010 | Must | Send acknowledgement for a pulled event only after durable processing.<br>Applies when: A consumer pulls events from a namespace. | Early acknowledgement can remove the only pending copy. | Interrupt processing before commit and confirm the event can be received again after lock expiry. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/event-grid/pull-delivery-overview) |
| EG-STD-011 | Must | Check the zone resilience of every dependency in the delivery path.<br>Applies when: The route must survive a zone outage. | A single-zone handler can interrupt a resilient route. | Verify regional support and show how the destination and storage survive the loss of one zone. | None | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/reliability/reliability-event-grid) |
| EG-STD-017 | Must | Test subscriber capacity at peak fan-out. | One publication can overwhelm several destinations at once. | Replay [your: peak event load] across all subscriptions and check delivery lag against [your: latency target]. | None | Approved exception only | Our choice |

## Recovery

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EG-STD-001 | Must | Enable dead-lettering to a protected storage container on every Basic push subscription.<br>Applies when: The subscription uses Basic push delivery. | A missing destination can lose undeliverable events. | Force a permanent delivery failure in a test environment and find the matching event in storage. | `true`<br>Input `dead_letter_enabled`<br>Our choice: Preserve failed deliveries for recovery. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/event-grid/delivery-and-retry) |
| EG-STD-002 | Must | Configure a Blob Storage dead-letter destination for each namespace subscription.<br>Applies when: The subscription belongs to a namespace topic. | A rejected event may otherwise be lost. | Confirm the destination accepts a test dead letter using the configured writer identity. | `true`<br>Input `namespace_dead_letter_enabled`<br>Our choice: Keep rejected events available for investigation. | Approved exception only | [Our choice](https://learn.microsoft.com/en-us/azure/event-grid/dead-letter-event-subscriptions-namespace-topics) |
| EG-STD-012 | Must | Rehearse replay from the dead-letter container. | A backlog without a tested recovery path can outlast retention. | Check that the replay owner can recover a failed event once within [your: recovery target]. | None | Approved exception only | Our choice |

## Monitoring

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EG-STD-013 | Must | Alert operators when delivery or dead-letter writes fail. | Unseen failures can exhaust the retry window. | Test each failure and confirm notification reaches the named responder before the relevant retry window closes. | None | Approved exception only | Our choice |

## Threat protection

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EG-STD-014 | Must | Alert on unauthorised publishing attempts.<br>Applies when: Client applications publish directly to the topic. | A compromised publisher can introduce false business events. | Send an unauthorised test request and trace the denial to the security alert. | None | Approved exception only | Our choice |

## Lifecycle

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EG-STD-015 | Must | Apply the approved retention rule to dead-letter payloads. | Failed events can expose personal data long after processing ends. | Compare the storage policy and retained event ages with [your: dead-letter retention period]. | None | Approved exception only | Our choice |

## Change

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EG-STD-016 | Must | Test subscription filters before changing routing. | A broad filter can disclose events to the wrong consumer. | Show that matching events arrive and excluded events stay out of the subscription. | None | Approved exception only | Our choice |

## Cost

| ID | Level | Requirement | Rationale | How to verify | Default | Exception | Basis |
| --- | --- | --- | --- | --- | --- | --- | --- |
| EG-STD-018 | Must | Apply the four GR-003 tags to every taggable resource at creation.<br>Applies when: The resource supports tags. | Missing tags leave shared charges unallocated. | Check cost_centre, owner, environment and data_classification against the approved values on each resource. | None | Approved exception only | Our choice |
| EG-STD-019 | Should | Record expected routing costs per subscriber. | Additional deliveries and retries can change the cost of a shared topic. | Check the estimate includes traffic, retry operations, private connectivity and dead-letter storage. | None | Record why | Our choice |

## Evidence and gaps

**Not checked** means nothing stops you getting it wrong. A linked test or runbook does
not show that a test passed or that a procedure has been exercised.

| ID | Set by | Checked by | Test or runbook | Gap | WAF |
| --- | --- | --- | --- | --- | --- |
| EG-STD-001 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| EG-STD-002 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| EG-STD-003 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| EG-STD-004 | [event-grid](../../infra/terraform/modules/integration/event-grid) | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/integration/event-grid/tests/requirements.tftest.hcl) | An external client must still demonstrate that the namespace rejects public access. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| EG-STD-005 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid network test is recorded. | [SE:06](https://learn.microsoft.com/en-us/azure/well-architected/security/networking) |
| EG-STD-006 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| EG-STD-007 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |
| EG-STD-008 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid encryption check is recorded. | [SE:07](https://learn.microsoft.com/en-us/azure/well-architected/security/encryption) |
| EG-STD-009 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid resilience test is recorded. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| EG-STD-010 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid resilience test is recorded. | [RE:07](https://learn.microsoft.com/en-us/azure/well-architected/reliability/self-preservation) |
| EG-STD-011 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid resilience test is recorded. | [RE:05](https://learn.microsoft.com/en-us/azure/well-architected/reliability/redundancy) |
| EG-STD-012 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid recovery exercise is recorded. | [RE:09](https://learn.microsoft.com/en-us/azure/well-architected/reliability/disaster-recovery) |
| EG-STD-013 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid alert test is recorded. | [RE:10](https://learn.microsoft.com/en-us/azure/well-architected/reliability/monitoring), [OE:07](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/observability) |
| EG-STD-014 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid threat detection test is recorded. | [SE:10](https://learn.microsoft.com/en-us/azure/well-architected/security/monitor-threats) |
| EG-STD-015 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid lifecycle check is recorded. | [SE:03](https://learn.microsoft.com/en-us/azure/well-architected/security/data-classification), [CO:10](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/optimize-data-costs) |
| EG-STD-016 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid release check is recorded. | [OE:11](https://learn.microsoft.com/en-us/azure/well-architected/operational-excellence/safe-deployments) |
| EG-STD-017 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid resilience test is recorded. | [PE:06](https://learn.microsoft.com/en-us/azure/well-architected/performance-efficiency/performance-test), [RE:06](https://learn.microsoft.com/en-us/azure/well-architected/reliability/scaling) |
| EG-STD-018 | [event-grid](../../infra/terraform/modules/integration/event-grid) | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md), [requirements.tftest.hcl](../../infra/terraform/modules/integration/event-grid/tests/requirements.tftest.hcl) | Verify deployed namespace tags against the approved cost catalogue. | [CO:03](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/collect-review-cost-data) |
| EG-STD-019 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid cost check is recorded. | [CO:02](https://learn.microsoft.com/en-us/azure/well-architected/cost-optimization/cost-model) |
| EG-STD-020 | You set it | Not checked | [event-grid-operations.md](../../architecture/runbooks/event-grid-operations.md) | No Event Grid access test is recorded. | [SE:05](https://learn.microsoft.com/en-us/azure/well-architected/security/identity-access) |

## Well-Architected coverage

The codes come from the Azure Well-Architected Framework design review checklists.
The mapping is repository judgement, not a Microsoft assessment, and a code on a line
does not mean the advice is met.

| Pillar | Lines |
| --- | --- |
| Reliability | 8 |
| Security | 9 |
| Cost Optimization | 3 |
| Operational Excellence | 2 |
| Performance Efficiency | 1 |
