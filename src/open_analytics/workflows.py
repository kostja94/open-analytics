import hashlib
import json
from datetime import date
from importlib.resources import files
from pathlib import Path
from .connectors import Resolver
from .analysis import page_comparison, traffic_changes
from .renderers import markdown
from .contracts import validate

WORKFLOWS = json.loads(files("open_analytics").joinpath("resources/workflows.json").read_text())

def execute(workflow, context, bindings, output, invoke=None):
    definition = WORKFLOWS[workflow]
    validate("page-ownership", context.get("page_ownership", []))
    datasets, receipts = {}, []
    resolver = Resolver(invoke)
    for name in definition["requires"]:
        candidates = [b for b in bindings if b["dataset"] == name]
        if len(candidates) != 1:
            raise ValueError(f"Exactly one binding required for {name}; got {len(candidates)}")
        rows, receipt = resolver.fetch(candidates[0])
        start, end = date.fromisoformat(receipt["start"]), date.fromisoformat(receipt["end"])
        if start > end:
            raise ValueError("Invalid date range")
        if any(not start <= date.fromisoformat(r["date"]) <= end for r in rows):
            raise ValueError(f"Rows outside declared window: {name}")
        datasets[name] = rows
        receipts.append(receipt)
    windows = {(r["start"], r["end"]) for r in receipts}
    if len(windows) != 1:
        raise ValueError("Dataset date windows must match")
    warnings = ["All results describe observed aggregate data; no user-level or causal attribution is established."]
    if len({r["timezone"] for r in receipts}) > 1:
        warnings.append("Source timezones differ. Daily aggregates cannot be timezone-converted; boundary dates may differ.")
    for r in receipts:
        if r["completeness"] != "complete":
            warnings.append(f"{r['dataset']} completeness: {r['completeness']}; totals may be incomplete.")
    if definition["analysis"] == "page-comparison":
        data = page_comparison(datasets, context)
        warnings.append("Search clicks and analytics sessions are different measures. Their ratio is not a conversion rate.")
        warnings.append("GSC and organic analytics can have different engine, consent and identity coverage; inspect manifest filters.")
        if data["matched_pages"] < data["total_pages"]:
            warnings.append("Unmatched page values remain unknown, not zero.")
        if workflow == "weekly-organic-performance":
            warnings.append("This version reports one supplied window; week-over-week comparison is not implemented.")
    else:
        data = traffic_changes(datasets["traffic-acquisition"])
        warnings.append("Descriptive change screening only; no statistical anomaly threshold or missing-day imputation.")
    findings = {"schema_version": 1, "workflow": workflow, "status": "calculated", "evidence": "normalized.json", "data": data, "warnings": warnings}
    manifest = {"version": "0.1.0", "workflow": workflow, "sources": receipts, "context": context}
    manifest["normalized_sha256"] = hashlib.sha256(json.dumps(datasets, sort_keys=True).encode()).hexdigest()
    rendered = markdown(findings)
    target = Path(output)
    target.mkdir(parents=True, exist_ok=False)
    for name, value in (("manifest.json", manifest), ("normalized.json", datasets), ("findings.json", findings)):
        (target / name).write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
    (target / "report.md").write_text(rendered, encoding="utf-8")
    return findings
