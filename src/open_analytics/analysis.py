"""Deterministic calculations; no acquisition, templates or agent dependencies."""
from collections import defaultdict
from .transforms import page_key, owner

def page_comparison(datasets, context):
    pages = defaultdict(lambda: {"clicks": None, "impressions": None, "sessions": None})
    for dataset, metrics in (("search-performance", ("clicks", "impressions")), ("landing-page-traffic", ("sessions",))):
        for row in datasets[dataset]:
            if dataset == "landing-page-traffic" and row["channel"] != context.get("channel", "Organic Search"):
                continue
            key = page_key(row["page_url"], context)
            for metric in metrics:
                pages[key][metric] = (pages[key][metric] or 0) + row[metric]
    output = []
    for page, values in sorted(pages.items()):
        values = dict(values)
        values.update(page_url=page, owner=owner(page, context))
        values["ctr"] = values["clicks"] / values["impressions"] if values["impressions"] else None
        values["match"] = "both" if values["clicks"] is not None and values["sessions"] is not None else "search-only" if values["clicks"] is not None else "analytics-only"
        output.append(values)
    return {"pages": output, "matched_pages": sum(p["match"] == "both" for p in output), "total_pages": len(output)}

def traffic_changes(rows):
    grouped = defaultdict(dict)
    for row in rows:
        grouped[(row["source"], row["medium"])][row["date"]] = row["sessions"]
    changes = []
    for (source, medium), series in sorted(grouped.items()):
        dates = sorted(series)
        if len(dates) < 2:
            continue
        prior, current = series[dates[-2]], series[dates[-1]]
        changes.append({"source": source, "medium": medium, "previous_date": dates[-2], "current_date": dates[-1], "previous_sessions": prior, "current_sessions": current, "delta": current-prior, "relative_change": (current-prior)/prior if prior else None})
    return {"changes": changes}
