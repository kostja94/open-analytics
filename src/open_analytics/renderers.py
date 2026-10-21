from importlib.resources import files
from string import Template

def safe(value):
    return str(value).replace("|", "\\|").replace("\n", " ").replace("\r", " ").replace("<", "&lt;").replace(">", "&gt;")

def markdown(findings):
    data = findings["data"]
    if "pages" in data:
        lines = ["| Page | Owner | Clicks | Impressions | Sessions | Match |", "|---|---|---:|---:|---:|---|"]
        for row in data["pages"]:
            lines.append("| " + " | ".join("unknown" if row[k] is None else safe(row[k]) for k in ("page_url", "owner", "clicks", "impressions", "sessions", "match")) + " |")
        summary = f"{data['matched_pages']} of {data['total_pages']} observed pages appear in both datasets."
    else:
        lines = ["| Source | Medium | Previous Date | Current Date | Session Change |", "|---|---|---|---|---:|"]
        for row in data["changes"]:
            lines.append("| " + " | ".join(safe(row[k]) for k in ("source", "medium", "previous_date", "current_date", "delta")) + " |")
        summary = "Changes compare the last two observed dates per source/medium; they do not establish causation."
    template = Template(files("open_analytics").joinpath("resources/report.txt").read_text(encoding="utf-8"))
    title = ("Organic page diagnostic snapshot (not a weekly report)"
             if findings["workflow"] == "weekly-organic-performance" else findings["workflow"])
    return template.substitute(title=title, summary=summary, results="\n".join(lines), warnings="\n".join("- " + safe(w) for w in findings["warnings"]))
