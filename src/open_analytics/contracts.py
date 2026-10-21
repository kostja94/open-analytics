"""Versioned dataset validation; no platform or transport dependencies."""
import math
from datetime import date
from importlib.resources import files
import json

CONTRACTS = json.loads(files("open_analytics").joinpath("resources/contracts.json").read_text())

def validate(dataset, rows):
    contract = CONTRACTS[dataset]
    seen = set()
    for index, row in enumerate(rows, 1):
        for field, kind in contract["fields"].items():
            value = row.get(field)
            if value is None or value == "":
                raise ValueError(f"{dataset} row {index}: missing {field}")
            if kind == "date":
                date.fromisoformat(value)
            elif kind == "number":
                if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                    raise ValueError(f"{dataset} row {index}: invalid {field}")
            elif not isinstance(value, str):
                raise ValueError(f"{dataset} row {index}: {field} must be text")
        key = tuple(row[k] for k in contract["grain"])
        if key in seen:
            raise ValueError(f"{dataset}: duplicate grain {key}")
        seen.add(key)
    return rows
