---
title: Roadmap
description: Track prototype capabilities and remaining integration work
type: task
date: 2026-10-21
updated: 2026-10-21
---

# Roadmap

## Implemented in v0.1

Five versioned dataset contracts, GSC/GA4 mappings, CSV transport, injectable MCP transport, explicit resolver, conservative URL normalization, ownership matching, three workflow entry points, Markdown template, JSON evidence bundles, CLI and synthetic fixtures. The full SEO weekly-report package is also present, with GSC/GA4 API collectors, optional Bing, two-period bundle, health checks, manual blocks and Referral rules.

## Next Iteration

Validate actual provider responses and the migrated weekly collectors; implement named MCP bridges; API authentication, pagination and quota handling for the Python runtime; structured completeness metadata; date coverage checks; baseline comparison in the Python runtime; conversion and revenue analysis; client context JSON Schema; richer evidence references; init/doctor commands.

Bing is available only through the migrated weekly collector and has not been revalidated here. Semrush, databases, browser acquisition, HTML/PDF output and plugin discovery are planned. Directory names alone are not treated as supported integrations.

## Legacy Migration

The reusable standalone SEO weekly-report package is now maintained here. The separate Python one-window summary is not parity-equivalent. Client-specific variants remain external context and must not be copied into this public repository. Retire the old source directory after independent review of copied files, bundle tests, references and privacy boundary.

## Publication

The repository is MIT licensed. PyPI packaging and Skills.sh discovery remain later milestones, after install, privacy and live connector validation.
