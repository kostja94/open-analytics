---
title: Architecture
description: Define module ownership, contracts and extension boundaries
type: spec
date: 2026-10-21
updated: 2026-10-21
---

# Architecture

## Dependency Boundaries

| Module | Responsibility | Location |
|---|---|---|
| Skills | Agent task selection and interpretation | skills/ |
| Workflows | Dataset requirements and orchestration | src/open_analytics/workflows.py |
| Contracts | Dataset fields, grain and validation | src/open_analytics/resources/contracts.json |
| Platforms | Platform field semantics and mapping | src/open_analytics/platforms.py |
| Transports | Read CSV or invoke an injected MCP caller | src/open_analytics/transports.py |
| Resolver | Validate supported platform/dataset bindings | src/open_analytics/connectors.py |
| Transforms | Conservative URL identity and ownership | src/open_analytics/transforms.py |
| Analysis | Deterministic platform-independent calculations | src/open_analytics/analysis.py |
| Templates | Report structure | src/open_analytics/resources/report.txt |
| Renderers | Present findings as Markdown | src/open_analytics/renderers.py |
| Context | External customer rules | examples/demo/config.json |

The full two-period SEO weekly report has one owner: `skills/seo-weekly-report/` (source-neutral evidence intake, optional Node API collectors and bundle, health checks and report instructions). Data collection is an adapter layer: Analytics MCP, an authorized in-app browser/computer-use session, user exports and API collectors can all supply evidence. The report does not require a Node bundle when another source provides sufficient, traceable data. Its generated data and client configuration are private. The Python `weekly-organic-performance` workflow is a separate, deliberately limited single-window page summary. Do not duplicate the full report template or bundle rules in the Python renderer until that workflow is deliberately replaced and parity tested.

Executable modules use one installable package rather than duplicate top-level implementations. Resources ship with the package. Empty future modules are not created.

## Composition

A connector is a supported platform/dataset mapping plus a transport. Provider-specific query construction and response decoding remain at the integration boundary. A generic transport cannot make every API or MCP implementation compatible. The Python prototype currently implements CSV and an injected MCP caller, not browser automation; browser observations enter the full weekly-report Skill through its evidence-intake contract rather than a claimed Python browser connector.

Bindings are explicit in v0.1. There is no automatic fallback. An unavailable transport fails visibly; malformed or incomplete data must never trigger silent fallback to a different population. Future resolution must compare scope, time window, freshness and completeness before switching.

## Dataset Meaning

The contracts file owns field types and grain. Contracts are separate datasets; a universal table mixing clicks, users, sessions and revenue would conceal incompatible scopes.

Search performance is date/page grain, with clicks and impressions. Query-level exports cannot be substituted or summed to reproduce page totals. Landing traffic is date/page/session-channel grain. Conversions contain event counts, not converted users or conversion rates. Revenue requires a separate currency-aware contract later.

Metadata belongs to the receipt: timezone, requested dates, filters, scope, completeness, retrieval time and source identity. Providers must declare sampling, thresholds, row limits and late data in completeness/filters until structured metadata is introduced.

URL identity preserves scheme, case-sensitive paths and meaningful query parameters; only configured parameters are dropped. Aggregate daily values cannot be moved to a new timezone after collection. Cross-platform joins compare aggregate page observations and cannot prove a visitor journey.

## Evidence and Client Isolation

Each result bundle preserves normalized input, source receipts, calculation output and its input hash. Results produced by this runtime are calculated observations. Interpretations and causal hypotheses require additional evidence and explicit labeling by the analyst.

Client configuration is provided externally. The repository contains only synthetic example.com data. Public examples must be self-contained, without machine-specific paths, customer reports or credentials.

## Extension Contract

Add a contract first when the required grain or measurement semantics differ. Add a platform mapping without changing the analysis; add a transport without redefining platform metrics. Prove equivalence with controlled fixtures and separately record any live validation.

Reusable theory remains outside this runtime's scope. Execution-specific rules have one owner in this repository. The former standalone weekly-report package has been migrated here as the sole maintained full-report entry; its collectors still require live-provider validation. Future platform adapters should share core contracts rather than introduce another report bundle.
