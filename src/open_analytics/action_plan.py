"""Generate an actionable report from an existing two-period SEO evidence bundle."""

from datetime import date
from math import isfinite


def _metric(row, key):
    value = row.get(key)
    if type(value) in (int, float) and isfinite(value) and value >= 0:
        return value
    return None


def _label(value):
    # Escape Markdown and HTML so imported labels are displayed as text.
    value = " ".join(value.split())
    return "".join(
        f"&#{ord(char)};" if char in "&<>\\`*_[]|~" else char for char in value
    )


def _periods(bundle):
    periods = []
    for name in ("current", "previous"):
        item = bundle["period"][name]
        start, end = date.fromisoformat(item["start"]), date.fromisoformat(item["end"])
        if end < start:
            raise ValueError(f"Invalid {name} date range")
        periods.append((start, end))
    current, previous = periods
    if previous[1] >= current[0] or current[1] - current[0] != previous[1] - previous[0]:
        raise ValueError("Provide two non-overlapping date ranges of equal length")
    return current, previous


def _opportunities(gsc):
    candidates = []
    for grain, field in (("pages", "url"), ("queries", "query")):
        rows = gsc.get(grain, [])
        if not isinstance(rows, list):
            raise ValueError(f"gsc.{grain} must be an array")
        for index, row in enumerate(rows):
            if not isinstance(row, dict):
                raise ValueError(f"gsc.{grain}[{index}] must be an object")
            label = row.get(field)
            if grain == "pages":
                label = row.get("fullUrl") or label
            if not isinstance(label, str) or not label.strip() or row.get("rowPresentCurrent") is False:
                continue
            clicks, impressions = _metric(row, "clicks"), _metric(row, "impressions")
            position = _metric(row, "position")
            if clicks is None or not impressions or clicks > impressions:
                continue
            previous = row.get("rowPresentPrevious") is not False
            clicks_prev = _metric(row, "clicksPrev") if previous else None
            impressions_prev = _metric(row, "impressionsPrev") if previous else None
            position_prev = _metric(row, "positionPrev") if previous else None
            evidence = f"current {clicks:g} clicks / {impressions:g} impressions ({clicks / impressions:.2%})"
            if clicks_prev is not None and impressions_prev and clicks_prev <= impressions_prev:
                evidence += f"; previous {clicks_prev:g} / {impressions_prev:g} ({clicks_prev / impressions_prev:.2%})"
            else:
                clicks_prev = None
                evidence += "; previous comparable metrics unavailable"
            if position:
                evidence += f"; average position {position:g}"
            if position_prev:
                evidence += f" vs {position_prev:g} previously"
            rules = []
            if grain == "pages" and clicks_prev is not None and clicks_prev - clicks >= 5:
                rules.append((clicks_prev - clicks, "Recover lost clicks", "Compare impressions, CTR and position for this page. Check its leading queries before editing and investigate the driver of the drop.", "clicks versus the baseline"))
            if (grain == "pages" and clicks_prev is not None and impressions >= 100
                    and impressions_prev >= 100 and position and position_prev
                    and abs(position - position_prev) <= 1):
                gap = impressions * (clicks_prev / impressions_prev) - clicks
                if gap >= 5:
                    rules.append((gap, "Recover CTR", "Inspect this page's leading queries and search snippet. Revise the title or description to match the verified intent.", "CTR and clicks at a comparable position"))
            if grain == "queries" and impressions >= 100 and position and 5 <= position <= 15:
                rules.append((0, "Improve a near-ranking query", "Open this query in GSC and identify its landing page. Check intent and competing results, then improve the most relevant existing page and its internal links.", "query position, clicks and the verified landing page"))
            if rules:
                score, title, action, metric = max(rules, key=lambda rule: rule[0])
                kind = "Query (landing page unverified)"
                if grain == "pages":
                    kind = "Page URL" if label.startswith(("https://", "http://")) else "Page path (full URL unverified)"
                candidates.append((score, impressions, label, kind, title, evidence, action, metric, f"gsc.{grain}[{index}]"))
    candidates.sort(key=lambda item: (-item[0], -item[1], item[2], item[-1]))
    return candidates[:10]


def action_plan(bundle):
    """Render a Markdown plan without acquiring data or modifying the site."""
    if not isinstance(bundle, dict) or bundle.get("schemaVersion") != "1.0.0":
        raise ValueError("Expected an SEO report bundle with schemaVersion 1.0.0")
    current, previous = _periods(bundle)
    gsc = bundle.get("gsc")
    if not isinstance(gsc, dict):
        raise ValueError("The action plan requires GSC page or query evidence")
    opportunities = _opportunities(gsc)
    lines = [
        "# 30-day SEO action plan", "",
        f"Evidence periods: {current[0]} to {current[1]} vs {previous[0]} to {previous[1]}.", "",
        "Coverage: GSC rows included in the input bundle. Weekly bundles contain selected rows. "
        "Older page rows may identify only a path. Page-level conversion value, query-to-page "
        "mapping, indexing and new-content demand were not evaluated.", "",
        "Priority: observed click loss or estimated clicks at the previous CTR, then query "
        "impressions. The CTR estimate assumes the previous rate holds at current impressions. "
        "Near-ranking queries require landing-page verification before edits.", "",
    ]
    if not opportunities:
        lines.extend(["No opportunities met the evidence thresholds.", ""])
    for rank, (score, _, label, kind, title, evidence, action, metric, reference) in enumerate(opportunities, 1):
        lines.extend([
            f"### {rank}. {title}", "",
            f"- {kind}: {_label(label)}",
            f"- Evidence: {evidence}. Source: `{reference}` (zero-based row).",
            f"- Priority basis: {score:.1f} additional clicks at the prior CTR (estimate)."
            if title == "Recover CTR" else
            f"- Priority basis: {score:g} observed lost clicks."
            if title == "Recover lost clicks" else
            "- Priority basis: current impressions and average position.",
            f"- Action: {action}",
            f"- Measure: {metric}.", "",
        ])
    lines.extend(["## Schedule", ""])
    if opportunities:
        followups = (
            "Confirm the baseline and assign each selected action an owner.",
            "Verify that the first edits are live and document what changed.",
            "Check early movement in the chosen metrics where data is available.",
            "Review outcomes over comparable windows and decide what to iterate.",
        )
        for week, followup in enumerate(followups):
            first_day = week * 7 + 1
            last_day = 30 if week == 3 else first_day + 6
            ranks = range(week * 3 + 1, min(week * 3 + 4, len(opportunities) + 1))
            work = f"Work through opportunities {', '.join(map(str, ranks))} in order. " if ranks else ""
            lines.append(f"- Days {first_day}-{last_day}: {work}{followup}")
    else:
        lines.append("- Days 1-30: confirm data coverage and rerun when comparable GSC evidence is available.")
    lines.extend(["", "## Tomorrow", ""])
    for rank, item in enumerate(opportunities[:3], 1):
        lines.append(f"{rank}. {_label(item[2])}: {item[6]}")
    if not opportunities:
        lines.append("1. Check that the bundle includes GSC page or query rows for both periods.")
    return "\n".join(lines) + "\n"
