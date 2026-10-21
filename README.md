---
title: Open Analytics
description: Project entry point and runnable example
type: index
date: 2026-10-21
updated: 2026-10-21
---

# Open Analytics

Open-source marketing analytics and growth intelligence workflows for AI agents.

Start with [Quickstart](docs/quickstart.md). Read [Architecture](docs/architecture.md) to extend the system and [Roadmap](docs/roadmap.md) for implementation status.

The maintained analytics skills are [analytics-tracking](skills/analytics-tracking/SKILL.md), [google-search-console](skills/google-search-console/SKILL.md), [seo-monitoring](skills/seo-monitoring/SKILL.md), [traffic-analysis](skills/traffic-analysis/SKILL.md), and [ai-traffic-tracking](skills/ai-traffic-tracking/SKILL.md). Each maps one-to-one to an old Marketing Skills entry, which remains only as a compatibility pointer. These methods may describe manual checks not yet automated by the runnable prototype.

For a two-period, multi-section SEO report, use [seo-weekly-report](skills/seo-weekly-report/SKILL.md). Its GSC/GA4 collectors, optional Bing collector, bundle checks and evidence-led report guidance are maintained together there. The Python `weekly-organic-performance` entry is only a single-window diagnostic snapshot, not a report or a duplicate full-report specification.

Client repositories keep their own configuration, credentials, raw exports and historical reports. The full SEO report accepts [traceable evidence](skills/seo-weekly-report/references/portable/evidence-intake.md) from Analytics MCP, authorized in-app browser/computer use, user exports or API; none is mandatory for every client. `OPEN_ANALYTICS_PROJECT_ROOT` is needed only when running the optional shared SEO, AI-source or [Referral backlink](skills/seo-weekly-report/references/portable/referral-analysis.md) API collectors against a client directory. AI-assistant reporting guidance is maintained in [ai-traffic-tracking's weekly reference](skills/ai-traffic-tracking/references/weekly-report.md); its collector builds evidence bundles, not an automatic narrative report.

Maintenance boundary: Open Analytics owns reusable collector code, platform adapters, bundle contracts, tests and generic analysis methods. Each client project owns its domain/property settings, classification and source registries, private credentials, raw evidence, project-specific judgments and dated reports. Client-specific audit scripts may consume an Open Analytics bundle but must not carry a second copy of the collector. A client documentation link to this repository locates the shared runtime; it does not make client facts part of Open Analytics.

The first release is a Python 3.11+ standard-library prototype with a runnable synthetic example, plus a migrated Node-based full weekly-report package. It is licensed under MIT. The Python runtime supports CSV input and an injectable MCP host callback; its live platform connections have not yet been validated. The migrated weekly collectors have not been revalidated against live provider accounts here. Run bundles remain local and should be reviewed before sharing.
