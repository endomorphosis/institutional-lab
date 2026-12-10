"""Reconcile two original, submitted-only England RTT press-notice tables."""
from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
MONTHS = ("2026-02", "2026-03")
ROWS = 23


@dataclass(frozen=True)
class Row:
    incomplete: int
    admitted: int
    non_admitted: int
    starts: int

    def __post_init__(self):
        if any(type(value) is not int or value < 0 for value in asdict(self).values()):
            raise ValueError("published counts must be nonnegative integers")


COUNT = r"([0-9]{1,3}(?:,[0-9]{3})+|[0-9]+)"
ROW = re.compile(rf"\s*(\S.*?) {{2,}}{COUNT}\s+[0-9]{{1,3}}\.[0-9]%\s+{COUNT}\s+{COUNT}\s+{COUNT}\s*")


def parse_table(text: str, month: str) -> dict[str, Row]:
    title = ("Table 1 – RTT pathways by treatment function, not including estimates for\n"
             f"missing acute trusts, {month}, England")
    if title not in text:
        raise ValueError(f"wrong submitted-only table for {month}")
    rows: dict[str, Row] = {}
    for line in text.splitlines():
        if match := ROW.fullmatch(line):
            name, *counts = match.groups()
            if name in rows:
                raise ValueError(f"duplicate treatment function: {name}")
            rows[name] = Row(*(int(v.replace(",", "")) for v in counts))
    if len(rows) != ROWS + 1 or tuple(rows)[-1] != "Total":
        raise ValueError(f"expected {ROWS} functions and a national total")
    for field in Row.__dataclass_fields__:
        if sum(getattr(v, field) for k, v in rows.items() if k != "Total") != getattr(rows["Total"], field):
            raise ValueError(f"national {field} does not reconcile to functions")
    return rows


def extract(source_dir: Path, pins: dict) -> dict:
    by_month = {}
    for month in MONTHS:
        pin = pins[month]
        source = source_dir / pin["local_name"]
        data = source.read_bytes()
        if len(data) != pin["bytes"] or hashlib.sha256(data).hexdigest() != pin["sha256"]:
            raise ValueError(f"source mismatch: {pin['local_name']}")
        page = str(pin["table_page"])
        layout = subprocess.run(
            ["pdftotext", "-f", page, "-l", page, "-layout", "-", "-"],
            input=data, capture_output=True, check=True, timeout=30
        ).stdout.decode("utf-8")
        by_month[month] = parse_table(layout, pin["title_month"])
    return by_month


def balance(opening: int, march: Row) -> dict[str, int]:
    completed = march.admitted + march.non_admitted
    starts_less_completed = march.starts - completed
    stock_decline = opening - march.incomplete
    residual = stock_decline + starts_less_completed
    return {
        "opening": opening,
        "closing": march.incomplete,
        "starts": march.starts,
        "admitted": march.admitted,
        "non_admitted": march.non_admitted,
        "completed": completed,
        "starts_less_completed": starts_less_completed,
        "stock_decline": stock_decline,
        "signed_residual": residual,
        "minimum_net_outflow_component": max(residual, 0),
        "minimum_net_inflow_component": max(-residual, 0),
    }


def render(tables: dict, pins: dict) -> dict:
    feb, mar = (tables[month] for month in MONTHS)
    if feb.keys() != mar.keys():
        raise ValueError("treatment-function names differ between snapshots")
    paired = {k: balance(feb[k].incomplete, mar[k]) for k in mar if k != "Total"}
    national = balance(feb["Total"].incomplete, mar["Total"])
    # Here each category's residual is represented as nonnegative outflow minus
    # nonnegative inflow. These minima describe an accounting decomposition,
    # not the event counts or causes of missing flows.
    directional = {
        f"sum_{key}": sum(v[key] for v in paired.values())
        for key in ("minimum_net_outflow_component", "minimum_net_inflow_component")
    }
    return {
        "schema": "nhs-rtt-stock-flow-v1",
        "scope": "England original submitted-only press-notice Table 1 snapshots; pathways",
        "source_sha256": {m: pins[m]["sha256"] for m in MONTHS},
        "published_tables": {m: {k: asdict(v) for k, v in tables[m].items()} for m in MONTHS},
        "national": national,
        "paired_treatment_functions": paired,
        "directional_minima_if_balanced_by_function": directional,
        "within_reported_completions_only": {
            "treatment_start_lower": national["admitted"],
            "treatment_start_upper": national["completed"],
            "assumption": "Admitted is a treatment start; non-admitted may or may not be.",
        },
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    pins = json.loads((HERE / "sources.json").read_text())
    report = json.dumps(render(extract(args.source_dir, pins), pins), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(report, end="")
    else:
        args.output.write_text(report, encoding="utf-8")


if __name__ == "__main__":
    main()
