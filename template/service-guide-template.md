# <Azure service> service guide

> Template: replace the prompts with service-specific, verified content.
> This document describes one Azure service. It does not define an end-to-end
> platform or workload architecture or compare services. Link to technology
> platform reference architectures, workload designs and selection guides.
> Platform RAs assess cross-component requirements and WAF trade-offs; this
> guide retains service-level behaviour, recommendations and validation.

## Document information

| Field | Value |
| --- | --- |
| Maturity | Guidance / buildable / verified; match front matter |
| Domain | <Domain from the Azure domain register> |
| Azure service | <Official service name> |
| Last reviewed | <YYYY-MM-DD> |
| Microsoft Learn sources checked | <YYYY-MM-DD or unverified, with limitation> |

Set the front matter `maturity` field to one level:

- **guidance**: written from Microsoft guidance, with `sources_checked`.
- **buildable**: Terraform, a deployment entrypoint and automated controls
  exist.
- **verified**: tested in Azure, with `verified_on` and `evidence`.

## Purpose and service scope

<Describe the service's role and the capabilities covered by this guide. State
what is not covered.>

## Service capabilities and constraints

| Capability or constraint | Service-specific guidance | Source |
| --- | --- | --- |
| <Capability, limit, dependency, or availability consideration> | <Verified behaviour or design implication> | <Microsoft Learn link> |

## Applicability

<Describe service-specific conditions or prerequisites. Do not compare it with
alternative services here; link to the relevant technology selection guide.>

## Service-specific design guidance

<Describe decisions and configuration considerations for this service alone.
Do not prescribe the topology or end-to-end flows of a particular workload.>

### Configuration and deployment

<Service-level settings, prerequisites, and configuration choices.>

### Identity, access, and security

<Service-specific identity, access, data protection, and security controls.>

### Availability, scaling, and recovery

<Service capabilities, limits, and service-level recovery considerations.>

### Monitoring and operations

<Service-specific diagnostics, signals, alerting, and operational tasks.>

### Cost considerations

<Service-specific billing factors and cost controls, citing current official
documentation where available.>

## Well-Architected Framework guidance

For each pillar, record recommendations that apply to this service in
isolation. Reference the authoritative Microsoft Learn guidance. Do not repeat
these service-level recommendations in a reference architecture; the
platform architecture should state which platform decisions use them, and
workload designs should cover their own choices and integrations.

### Reliability

- **Service considerations:** <Service-level reliability behaviour or constraints>
- **Recommendations:** <Service-specific recommendations>
- **Validation:** <How an operator verifies the configuration>
- **Sources:** <Microsoft Learn links>

### Security

- **Service considerations:** <Service-level security behaviour or constraints>
- **Recommendations:** <Service-specific recommendations>
- **Validation:** <How an operator verifies the configuration>
- **Sources:** <Microsoft Learn links>

### Cost Optimization

- **Service considerations:** <Service-specific cost drivers>
- **Recommendations:** <Service-level cost controls>
- **Validation:** <How an operator reviews cost and usage>
- **Sources:** <Microsoft Learn links>

### Operational Excellence

- **Service considerations:** <Service-specific operational behaviour>
- **Recommendations:** <Service-level operations and observability practices>
- **Validation:** <How an operator verifies operational readiness>
- **Sources:** <Microsoft Learn links>

### Performance Efficiency

- **Service considerations:** <Service-specific performance and scaling behaviour>
- **Recommendations:** <Service-level performance guidance>
- **Validation:** <How an operator tests and monitors performance>
- **Sources:** <Microsoft Learn links>

## Service validation checklist

- [ ] <Verify a service-specific configuration requirement>
- [ ] <Verify service-level security and access controls>
- [ ] <Verify diagnostics and operational readiness>
- [ ] <Review current service limits, availability, and cost documentation>

## Related artefacts

- Technology platform reference architectures using this service: <Existing paths or gap>
- Workload architectures using this service: <Existing paths or gap>
- Service patterns and deployment components: <Existing paths or gap>
- Technology selection guide: <Path, if available>
- Related ADRs and guardrails: <Stable identifiers and paths>

## Microsoft Learn sources

- [Azure Well-Architected Framework service guides](https://learn.microsoft.com/en-us/azure/well-architected/service-guides/)
- [Azure Well-Architected Framework pillars](https://learn.microsoft.com/en-us/azure/well-architected/pillars)
- <Official service documentation and service guide>

