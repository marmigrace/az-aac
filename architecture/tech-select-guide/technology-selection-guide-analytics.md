---
type: selection-guide
maturity: guidance
sources_checked: 2026-12-08
review_by: 2027-06-08
---

# Technology Selection Guide - Analytics

## 1. Business Context

### 1.1 Drivers & Objectives

Choose services by analysis pattern, data volume, latency, query needs, and operational requirements.

### 1.2 Scope

| In scope | Out of scope |
| --- | --- |
| Azure Databricks and Azure Data Explorer | Operational databases, which the Databases guide covers |
| New builds and migrations | Platform monitoring in Log Analytics workspaces |
| | Detailed design for a chosen technology is covered by its Reference Architecture ([Databricks](../reference-architectures/data/azure-databricks-platform.md), [Data Explorer](../reference-architectures/data/azure-data-explorer-platform.md), and exception candidate [Microsoft Fabric](../reference-architectures/data/microsoft-fabric-platform.md)) and patterns. |

## 2. Selection Guidance

### 2.1 Selection Principles

Choose a service by analysis pattern, data volume, latency, query needs, and
operational requirements.

### 2.2 Decision Tree

Apply the decision tree separately to each analytics need, including distinct
preparation, batch-serving or streaming/low-latency query needs. Stop at the
first yes. The result is a starting candidate, confirmed by the
[selection validation](#41-selection-validation) checks.

1. Is one SaaS platform for all analytics required? Architecture review
   (candidate: Microsoft Fabric).
2. Is it near real-time analysis or low-latency query of high-volume event, log
   or telemetry data? **Azure Data Explorer**.
3. Is it large-scale data processing, data engineering in a lakehouse or
   machine learning? **Azure Databricks**.
4. None of these: architecture review.

### 2.3 Alternatives and Exceptions

| What the defaults can't provide | Use instead |
| --- | --- |
| None of the above fits, such as one SaaS platform for all analytics | An architecture review. Candidates include Microsoft Fabric |

## 3. Technology Options

### 3.1 Options Summary

| Technology | Service model | Description | Microsoft Learn |
| --- | --- | --- | --- |
| Azure Databricks | PaaS | Apache Spark-based analytics platform for large-scale data processing and machine learning | [Microsoft Learn](https://learn.microsoft.com/azure/databricks/introduction/) |
| Azure Data Explorer | PaaS | Analytics over large volumes of streaming and log data, queried with KQL | [Microsoft Learn](https://learn.microsoft.com/azure/data-explorer/data-explorer-overview) |

### 3.2 Data and Query

| Technology | Data | Query language | Network isolation | Suits |
| --- | --- | --- | --- | --- |
| Data Explorer | Time-stamped events and telemetry | Kusto Query Language (KQL) | Private endpoints. [Virtual network injection was retired by 1 February 2025](https://learn.microsoft.com/en-us/azure/data-explorer/security-network-migrate-vnet-to-private-endpoint) | Near real-time analysis of high-volume event data |
| Databricks | not assessed | not assessed | not assessed | Large-scale data processing, lakehouse data engineering and machine learning |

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

| Scenario | Outcome | Reason |
| --- | --- | --- |
| A data set built from several source systems for reporting | Azure Databricks | Data engineering in a lakehouse; apply the selection guide separately to any distinct low-latency or streaming-serving need |
| Analysis of high-volume business events streamed from Event Hubs | Azure Data Explorer | Time-series analytics on event data |

## 5. References

| Reference | What it supports |
| --- | --- |
| [What is Azure Databricks?](https://learn.microsoft.com/azure/databricks/introduction/) | Databricks features |
| [What is Azure Data Explorer?](https://learn.microsoft.com/azure/data-explorer/data-explorer-overview) | Data Explorer features |
| [Migrate from virtual network injection to private endpoints](https://learn.microsoft.com/en-us/azure/data-explorer/security-network-migrate-vnet-to-private-endpoint) | Retirement of virtual network injection |
