---
type: selection-guide
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Technology Selection Guide - Networking

## 1. Business Context

### 1.1 Drivers & Objectives

Select network services based on traffic origin, protocol, exposure, and required security controls.

### 1.2 Scope

| In scope | Out of scope |
| --- | --- |
| New builds and migrations | Global load balancing across regions, such as Front Door and Traffic Manager, which needs an architecture review |
| | Detailed design for a chosen technology is covered by its Reference Architecture ([regional traffic management](../reference-architectures/networking/regional-traffic-management-platform.md), and exception candidate [edge connectivity and traffic management](../reference-architectures/networking/edge-connectivity-traffic-management-platform.md)) and patterns. |
| | Ingress to Kubernetes workloads, which requires workload-specific design |

## 2. Selection Guidance

### 2.1 Selection Principles

Traffic is routed first by where it comes from, then by protocol.

### 2.2 Decision Tree

Apply to each traffic path. Stop at the first yes. The result is a starting
candidate; confirm it with the [selection validation](#41-selection-validation)
checks. Kubernetes ingress is out of scope.

1. Is routing across regions or a content delivery network needed?
   Architecture review (candidates: Front Door, Traffic Manager).
2. Is it HTTP or HTTPS web or API traffic, from the internet or internal?
   **Application Gateway with WAF**.
3. Is it internet traffic that is not web or API? Architecture review.
4. Is it internal TCP or UDP traffic that needs regional load distribution?
   **Azure Load Balancer**.
5. None of these: architecture review.

### 2.3 Alternatives and Exceptions

| What the defaults can't provide | Use instead |
| --- | --- |
| None of the above fits, such as internet traffic that isn't web or API, routing across regions or a content delivery network in Azure | An architecture review. Candidates include Azure Front Door and Traffic Manager |

## 3. Technology Options

### 3.1 Options Summary

| Technology | Service model | Description | Microsoft Learn |
| --- | --- | --- | --- |
| Azure Application Gateway with WAF | PaaS | Layer 7 web load balancer with WAF on supported web listeners; also supports TCP/TLS Layer 4 proxying without WAF. Microsoft Learn: <https://learn.microsoft.com/en-us/azure/application-gateway/tcp-tls-proxy-overview> | [Microsoft Learn](https://learn.microsoft.com/azure/application-gateway/overview) |
| Azure Load Balancer | PaaS | Layer 4 load balancer, Standard SKU, regional tier within a region. A [global tier](https://learn.microsoft.com/en-us/azure/architecture/guide/technology-choices/load-balancing-overview) exists and is out of scope here | [Microsoft Learn](https://learn.microsoft.com/azure/load-balancer/load-balancer-overview) |

### 3.2 Traffic and Security

| Technology | Layer | Traffic | Web application firewall | TLS termination | Zone redundancy |
| --- | --- | --- | --- | --- | --- |
| Application Gateway v2 | Layer 7 | HTTP, HTTPS, HTTP/2 and WebSocket. Its TCP and TLS proxy has no WAF | Yes, on the WAF tier | Yes | Yes |
| Load Balancer, Standard | Layer 4 | Any TCP or UDP | No | No. TLS passes through to the backend | Yes |

This guide does not compare cost or billing drivers. Assess them for each
candidate before selecting.

## 4. Applicability

### 4.1 Selection Validation

| Check | Evidence |
| --- | --- |
| Every feature the design needs is available on the chosen service | Feature list checked against Microsoft Learn |
| An accountable team can operate and support the service | Service ownership and support plan |

### 4.2 Use Cases

These are illustrations.

| Scenario | Candidate | Reason |
| --- | --- | --- |
| HTTP or HTTPS traffic needs Layer 7 routing and web application firewall controls | Application Gateway with WAF | Supports Layer 7 routing and WAF capabilities |
| TCP or UDP traffic needs regional load distribution | Azure Load Balancer | Provides Layer 4 load balancing |

## 5. References

| Reference | What it supports |
| --- | --- |
| [Load-balancing options](https://learn.microsoft.com/azure/architecture/guide/technology-choices/load-balancing-overview) | Decision tree logic and service comparison |
| [What is Azure Application Gateway?](https://learn.microsoft.com/azure/application-gateway/overview) | Application Gateway features |
| [What is Azure Load Balancer?](https://learn.microsoft.com/azure/load-balancer/load-balancer-overview) | Load Balancer features |
