"""Conservative URL identity and explicit ownership."""
from fnmatch import fnmatchcase
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode, urljoin

def page_key(value, context):
    if value == "(not set)":
        return value
    parsed = urlsplit(urljoin(context["site_url"], value))
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError(f"Invalid page URL: {value}")
    drop = set(context.get("drop_query_parameters", []))
    query = urlencode(sorted((k, v) for k, v in parse_qsl(parsed.query, keep_blank_values=True) if k not in drop))
    path = parsed.path or "/"
    if context.get("strip_trailing_slash") and path != "/":
        path = path.rstrip("/")
    return urlunsplit((parsed.scheme.lower(), parsed.netloc.lower(), path, query, ""))

def owner(url, context):
    if urlsplit(url).netloc != urlsplit(context["site_url"]).netloc:
        return "unassigned"
    matches = {r["owner"] for r in context.get("page_ownership", []) if fnmatchcase(urlsplit(url).path, r["pattern"])}
    if len(matches) > 1:
        raise ValueError(f"Ambiguous page ownership: {url}")
    return next(iter(matches), "unassigned")
