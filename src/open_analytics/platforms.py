"""Platform semantics. Only supported, explicitly mapped fields are accepted."""
from datetime import datetime
from .contracts import CONTRACTS, validate

MAPPINGS = {
    ("gsc", "search-performance"): {"date": "date", "page_url": "page", "clicks": "clicks", "impressions": "impressions"},
    ("ga4", "landing-page-traffic"): {"date": "date", "page_url": "landingPagePlusQueryString", "channel": "sessionDefaultChannelGroup", "sessions": "sessions"},
    ("ga4", "traffic-acquisition"): {"date": "date", "source": "sessionSource", "medium": "sessionMedium", "sessions": "sessions"},
    ("ga4", "conversions"): {"date": "date", "page_url": "landingPagePlusQueryString", "channel": "sessionDefaultChannelGroup", "event_name": "eventName", "events": "keyEvents"},
    ("generic", "page-ownership"): {"pattern": "pattern", "owner": "owner"},
}

def normalize(platform, dataset, raw, mapping=None):
    fields = mapping or MAPPINGS[(platform, dataset)]
    result = []
    for row in raw:
        item = {}
        for target, kind in CONTRACTS[dataset]["fields"].items():
            source = fields.get(target)
            if source not in row:
                raise ValueError(f"Missing source column for {target}: {source}")
            value = row[source]
            if kind == "number":
                value = float(value)
            elif kind == "date" and len(str(value)) == 8:
                value = datetime.strptime(str(value), "%Y%m%d").date().isoformat()
            item[target] = value
        result.append(item)
    return validate(dataset, result)
