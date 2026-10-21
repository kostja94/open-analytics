"""Explicit bindings compose platform adapters with available transports."""
from datetime import datetime, timezone
from .platforms import normalize, MAPPINGS
from .transports import CsvTransport, McpTransport, Unavailable

class Resolver:
    def __init__(self, invoke=None):
        self.transports = {"csv": CsvTransport(), "mcp": McpTransport(invoke)}

    def fetch(self, binding):
        platform, dataset = binding["platform"], binding["dataset"]
        if (platform, dataset) not in MAPPINGS:
            raise ValueError(f"Unsupported platform/dataset: {platform}/{dataset}")
        for field in ("timezone", "start", "end", "filters", "scope", "completeness"):
            if field not in binding:
                raise ValueError(f"Binding must declare {field}")
        transport = self.transports.get(binding["transport"])
        if transport is None:
            raise Unavailable(f"Transport not implemented: {binding['transport']}")
        rows, receipt = transport.fetch(binding)
        receipt.update({k: binding[k] for k in ("platform", "dataset", "timezone", "start", "end", "filters", "scope", "completeness")})
        receipt["retrieved_at"] = datetime.now(timezone.utc).isoformat()
        receipt["contract_version"] = 1
        return normalize(platform, dataset, rows, binding.get("mapping")), receipt
