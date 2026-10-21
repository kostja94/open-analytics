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

The first release is a Python 3.11+ standard-library prototype with a runnable synthetic example. It is licensed under MIT. CSV input and an injectable MCP host callback are supported; live platform connections have not yet been validated. Run bundles remain local and should be reviewed before sharing.
