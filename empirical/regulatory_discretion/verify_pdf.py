"""Check the published-cell fixture against the pinned PDF with pdftotext."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

from empirical.regulatory_discretion.benchmark import SOURCE


PANEL_LABELS = (
    ("A", (
        ("assigned_inspections", "Number of inspections assigned in treatment"),
        ("total_inspections", "Total inspections, annual"),
        ("initial_inspections", "Initial inspections, annual"),
    )),
    ("B", (
        ("perceived_inspections_2008", "Perceived inspections, 2008"),
        ("perceived_inspections_2009", "Perceived inspections, 2009"),
        ("perceived_inspections_2010", "Perceived inspections, 2010"),
        ("perceived_notices_closures_2010", "Total perceived notices"),
    )),
    ("C", (
        ("any_reading", "Pollution reading ever collected"),
        ("any_above_limit", "Any pollution reading above limit"),
        ("count_above_limit", "Number of pollution readings above limit"),
        ("citations", "Total citations"),
        ("water_citations", "Total water citations"),
        ("air_citations", "Total air citations"),
        ("closure_warnings", "Total closure warnings"),
        ("closure_directions", "Total closure directions"),
        ("bank_guarantees", "Total bank guarantees"),
        ("equipment_mandates", "Total equipment mandates"),
        ("utility_disconnections", "Total utility disconnections"),
    )),
)
NUMBER = re.compile(r"-?\d+(?:\.\d+)?")


def numeric_columns(line: str) -> list[str]:
    # pdftotext renders one of the publisher's decimal separator glyphs as U+0002.
    stable_line = line.replace("\x02", ".").replace("−", "-").replace("·", ".")
    _, *columns = re.split(r"\s{2,}", stable_line.strip())
    return NUMBER.findall(" ".join(columns))


def after_label(lines: list[str], prefix: str) -> tuple[str, str]:
    found = [i for i, line in enumerate(lines) if line.strip().startswith(prefix)]
    if len(found) != 1 or found[0] == len(lines) - 1:
        raise ValueError(f"expected exactly one complete row starting with {prefix!r}")
    return lines[found[0]], lines[found[0] + 1]


def wrapped_columns(line: str, left: str, right: str) -> list[str]:
    stable_line = line.replace("\x02", ".").replace("−", "-").replace("·", ".")
    return re.findall(re.escape(left) + f"({NUMBER.pattern})" + re.escape(right), stable_line)


def parse_table_ii(table: str) -> dict:
    panels = re.split(r"(?m)^\s*Panel ([ABC])\. [^\n]+\n", table)[1:]
    parts = dict(zip(panels[::2], panels[1::2]))
    if panels[::2] != ["A", "B", "C"]:
        raise ValueError("unexpected Table II panel markers")
    output = {}
    for panel, mapping in PANEL_LABELS:
        lines = parts[panel].split("\n")
        nline, _ = after_label(lines, "Observations")
        arm_n = [int(n) for n in numeric_columns(nline)]
        if len(arm_n) != 2:
            raise ValueError("expected two arm counts")
        cells = {}
        for key, label in mapping:
            row, errors = after_label(lines, label)
            means = numeric_columns(row)
            sd = wrapped_columns(errors, "[", "]")
            se = wrapped_columns(errors, "(", ")")
            if len(means) != 3 or len(sd) != 2 or len(se) != 1:
                raise ValueError(f"unexpected Table II columns for {key}")
            cells[key] = [*means, *se, *sd]
        output[panel] = {"arm_n": arm_n, "cells": cells}
    return output


def parse_table_iii_b(table: str) -> dict:
    _, panel = table.split("Panel B. Plant-by-Pollutant Level Pollution", 1)
    lines = panel.split("\n")
    effects = {}
    for key, label in (
        ("inspection", "Inspection treatment"),
        ("audit", "Audit treatment"),
        ("interaction", "Audit × inspection treatment"),
    ):
        row, errors = after_label(lines, label)
        effect = numeric_columns(row)
        se = wrapped_columns(errors, "(", ")")
        if len(effect) != 2 or len(se) != 2:
            raise ValueError(f"unexpected Table III B columns for {key}")
        effects[key] = [effect[0], se[0], effect[1], se[1]]
    means = numeric_columns(after_label(lines, "Control mean")[0])
    n = [int(x) for x in numeric_columns(after_label(lines, "Observations")[0])]
    if len(means) != 2 or len(n) != 2:
        raise ValueError("expected two Table III B summary columns")
    return {"n": n, "control_means": means, "effects": effects}


def verify_text(layout: str, cells: dict) -> tuple[int, int]:
    # Match complete header lines, not mentions in the body or Roman-numeral prefixes.
    _, ii, iii = re.split(r"(?m)^\s*TABLE II(I?)\s*$", layout)[::2]
    table_ii = parse_table_ii(ii.split("\f", 1)[0])
    table_iii_b = parse_table_iii_b(iii.split("\f", 1)[0])
    if table_ii != cells["table_ii"]:
        raise ValueError("Table II differs from the pinned fixture")
    if table_iii_b != cells["table_iii_b"]:
        raise ValueError("Table III B differs from the pinned fixture")
    return sum(len(p["cells"]) for p in table_ii.values()), 2 * len(table_iii_b["effects"])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, help="published PDF from the fixture's paper_pdf URL")
    args = parser.parse_args()
    cells = json.loads(SOURCE.read_text())
    if sha256(args.pdf.read_bytes()).hexdigest() != cells["paper_pdf_sha256"]:
        parser.error("input PDF does not match the pinned source")
    raw_layout = subprocess.check_output(["pdftotext", "-layout", str(args.pdf), "-"])
    ii, iii = verify_text(raw_layout.decode("utf-8"), cells)
    print(f"Verified {ii} Table II rows and {iii} Table III B coefficient/SE pairs.")


if __name__ == "__main__":
    main()
