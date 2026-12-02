---
title: Quickstart
description: Run the synthetic page analysis and inspect its evidence
type: spec
date: 2026-10-21
---

# Quickstart

From the repository root:

```powershell
python -m pip install -e .
open-analytics discover
open-analytics run page-level-gsc-ga4-analysis --config examples/demo/config.json --output runs/demo
python -m unittest discover -s tests -v
```

Use a fresh output directory for each run. Existing runs are never overwritten.

The output contains report.md, findings.json, normalized.json and manifest.json. The example deliberately includes an unmatched page, tracking parameters and different source timezones.

CSV input must have a single header row. Map alternative export headers explicitly with a binding's mapping object. UI exports with summary headers or missing date dimensions require preparation; they are not silently guessed.

The other runnable workflows are weekly-organic-performance (a single-window **diagnostic snapshot, not a weekly report**) and traffic-anomaly-investigation (last two observed dates per source/medium). Use the same example config.

For an embedded MCP host, call open_analytics.workflows.execute with an invoke(tool, arguments) callback. The host performs tool discovery, authentication and provider-specific response decoding, returning a rows array in a dictionary. The CLI does not open an MCP session. Test callbacks are fixtures, not live integration evidence.

Run bundles can contain sensitive context and normalized data. Store real runs privately and review them before sharing.

For the separate full two-period SEO report, start from [seo-weekly-report](../skills/seo-weekly-report/SKILL.md). Its [evidence intake](../skills/seo-weekly-report/references/portable/evidence-intake.md) accepts Analytics MCP, authorized browser observations, user exports or the optional Node API collector. Only the API collector requires project-specific credentials; the Python demo command above does not produce a full report.

## Generate a 30-day SEO action plan

```powershell
open-analytics seo-action-plan --bundle examples/demo/seo-report-bundle.json
```

Pass an existing SEO weekly-report bundle or a bundle with two equal, non-overlapping periods. The demo compares two 90-day periods. The command uses the supplied evidence only, so a weekly bundle produces a plan based on those weeks. Use `--output plan.md` to save the report to a new file. Keep plans based on private data in your project's private output directory.
