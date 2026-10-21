"""Acquisition mechanisms return rows plus provenance, independent of platform."""
import csv
import hashlib
from pathlib import Path

class Unavailable(RuntimeError):
    pass

class CsvTransport:
    def fetch(self, binding):
        path = Path(binding["path"])
        payload = path.read_bytes()
        with path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.DictReader(stream))
        return rows, {"transport": "csv", "input_sha256": hashlib.sha256(payload).hexdigest()}

class McpTransport:
    """Host supplies a callable(tool_name, arguments), not credentials or an SDK."""
    def __init__(self, invoke=None):
        self.invoke = invoke

    def fetch(self, binding):
        if self.invoke is None:
            raise Unavailable("MCP requires a host-provided invoke callback")
        response = self.invoke(binding["tool"], binding.get("arguments", {}))
        if not isinstance(response, dict) or not isinstance(response.get("rows"), list):
            raise ValueError("MCP bridge must return {rows: [...]} after decoding its provider response")
        return response["rows"], {"transport": "mcp", "tool": binding["tool"]}
