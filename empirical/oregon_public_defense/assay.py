"""Replay two OPDC Roberts case tables without equating exit with counsel."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess

INPUT = Path(__file__).with_name("inputs.json")
INPUT_SHA256 = "4d66fb5224530bf90e406414ab31cfd6e9f746f2672dc5c4d256d07d152eadb1"
COUNTIES = ("multnomah", "washington", "jackson", "douglas", "all_others", "statewide")
MONTHS = ("february", "march", "april", "may", "june", "july", "august")
TYPES = ("misdemeanor", "c_felony", "a_or_b_felony", "other")
T1 = ("total_exits", "monthly_dismissals", "published_roberts_dismissals", "printed_percent_roberts_of_exits")
T2 = ("published_roberts_dismissals", "refiles", "refiles_by_type", "printed_percent_dismissals_refiled",
      "refiles_on_unrepresented_list_at_close", "printed_percent_refiles_on_list")


def _fields(value, fields, label):
    if type(value) is not dict or value.keys() != set(fields):
        raise ValueError(f"unexpected fields: {label}")


def _count(n):
    if type(n) is not int or n < 0:
        raise ValueError("expected nonnegative case count")
    return n


def _number(text):
    if not re.fullmatch(r"(?:[0-9]+|[1-9][0-9]{0,2}(?:,[0-9]{3})+)", text):
        raise ValueError(f"unexpected displayed count: {text}")
    return int(text.replace(",", ""))


def _percent(text):
    if not text.endswith("%"):
        raise ValueError("expected displayed percent")
    return _number(text[:-1])


def _section_rows(text, *, table2, month_count):
    pattern = r"^[ \t]*(Multnomah|Washington|Jackson|Douglas|All others|Total)[ \t]+([0-9].*)$"
    rows = {}
    for match in re.finditer(pattern, text, re.M | re.I):
        label, cells = match.groups()
        key = "statewide" if label.lower() == "total" else label.lower().replace(" ", "_")
        if key in rows:
            raise ValueError(f"duplicate source county row: {key}")
        cells = cells.split()
        if table2:
            if len(cells) != 9:
                raise ValueError(f"unexpected Table 2 cell count: {key}")
            types = [None if cell == "-" else _number(cell) for cell in cells[2:6]]
            rows[key] = dict(zip(T2, (_number(cells[0]), _number(cells[1]), dict(zip(TYPES, types, strict=True)),
                                      _percent(cells[6]), _number(cells[7]), _percent(cells[8])), strict=True))
        else:
            if len(cells) != month_count + 3:
                raise ValueError(f"unexpected Table 1 cell count: {key}")
            months = dict(zip(MONTHS[:month_count], map(_number, cells[1:-2]), strict=True))
            rows[key] = dict(zip(T1, (_number(cells[0]), months, _number(cells[-2]), _percent(cells[-1])),
                                 strict=True))
    _fields(rows, COUNTIES, "all county and statewide rows")
    return rows


def parse_tables(text, month_count):
    if type(month_count) is not int or month_count not in (6, 7):
        raise ValueError("unsupported cumulative month count")
    headings = list(re.finditer(r"^[ \t]*Table ([12])\. [^\n]+\n", text, flags=re.M))
    if [heading[1] for heading in headings] != ["1", "2"]:
        raise ValueError("expected one Table 1 and one Table 2 in order")
    return {
        "table_1": _section_rows(text[headings[0].end():headings[1].start()], table2=False,
                                month_count=month_count),
        "table_2": _section_rows(text[headings[1].end():], table2=True, month_count=month_count),
    }


def _share(n, d):
    return str(Fraction(n, d)) if d else None


def _rounding_is_consistent(n, d, printed):
    printed = _count(printed)
    if printed > 100:
        raise ValueError("invalid displayed percentage")
    return (abs(Fraction(n*100, d) - printed) <= Fraction(1, 2)) if d else None


def conditional_effective_bounds(refiled, listed):
    """Sharp under the compatibility assumption effective => not listed at close."""
    ref, listed = _count(refiled), _count(listed)
    if listed > ref:
        raise ValueError("listed refiles exceed all refiles")
    return [0, ref-listed]


def _county(t1, t2, month_count):
    _fields(t1, T1, "Table 1 row")
    _fields(t2, T2, "Table 2 row")
    _fields(t1["monthly_dismissals"], MONTHS[:month_count], "Table 1 cumulative month columns")
    _fields(t2["refiles_by_type"], TYPES, "Table 2 types")
    monthly, types = t1["monthly_dismissals"], t2["refiles_by_type"]
    summed_months = sum(map(_count, monthly.values()))
    summed_types = sum(_count(x) for x in types.values() if x is not None)
    exits = _count(t1["total_exits"])
    dismissals = _count(t1["published_roberts_dismissals"])
    refiles = _count(t2["refiles"])
    listed = _count(t2["refiles_on_unrepresented_list_at_close"])
    if not listed <= refiles <= dismissals <= exits or dismissals != _count(t2["published_roberts_dismissals"]):
        raise ValueError("invalid case ledger or Tables 1 and 2 dismissal totals disagree")
    if summed_types != refiles:
        raise ValueError("numeric refiling type cells do not reconcile to reported refiles")
    unknown = refiles-listed
    return {
        "table_1_displayed": t1,
        "table_2_displayed": t2,
        "reconciliation": {
            "sum_monthly_dismissal_cells": summed_months,
            "sum_monthly_cells_minus_published_dismissals": summed_months-dismissals,
            "sum_numeric_refile_type_cells": summed_types,
            "numeric_refile_type_sum_minus_published_refiles": summed_types-refiles,
            "refile_type_cells_printed_as_dash": [t for t in TYPES if types[t] is None],
        },
        "derived": {
            "other_list_exits_residual": exits-dismissals,
            "refiles_not_on_list_at_close_complement": unknown,
            "dismissals_share_of_list_exits": _share(dismissals, exits),
            "refiled_share_of_published_dismissals": _share(refiles, dismissals),
            "listed_share_of_refiles_at_close": _share(listed, refiles),
            "not_listed_share_of_refiles_at_close": _share(unknown, refiles),
            "conditional_effective_counsel_case_count_bounds": conditional_effective_bounds(refiles, listed),
            "conditional_effective_counsel_share_among_all_refiles_bounds": (
                [_share(0, refiles), _share(unknown, refiles)] if refiles else None),
        },
        "printed_percentage_checks_consistent_with_nearest_whole_point": {
            "dismissals_share_of_list_exits": _rounding_is_consistent(
                dismissals, exits, t1["printed_percent_roberts_of_exits"]),
            "refiled_share_of_published_dismissals": _rounding_is_consistent(
                refiles, dismissals, t2["printed_percent_dismissals_refiled"]),
            "listed_share_of_refiles_at_close": _rounding_is_consistent(
                listed, refiles, t2["printed_percent_refiles_on_list"]),
        },
    }


def _reconcile_statewide(t1, t2, month_count):
    # The five non-total rows partition the displayed table, not matched case histories.
    def diff(table, key, subkey=None):
        def get(row):
            value = table[row][key]
            return value if subkey is None else value[subkey]

        printed = _count(get("statewide"))
        return sum(_count(v) for row in COUNTIES[:-1] if (v := get(row)) is not None) - printed

    return {
        "table_1_exits": diff(t1, "total_exits"),
        "table_1_displayed_dismissals": diff(t1, "published_roberts_dismissals"),
        "table_1_month_cells": {m: diff(t1, "monthly_dismissals", m) for m in MONTHS[:month_count]},
        "table_2_displayed_dismissals": diff(t2, "published_roberts_dismissals"),
        "table_2_refiles": diff(t2, "refiles"),
        "table_2_numeric_type_cells": {k: diff(t2, "refiles_by_type", k) for k in TYPES},
        "table_2_listed_refiles": diff(t2, "refiles_on_unrepresented_list_at_close"),
    }


def _vintage(record, month_count):
    _fields(record, ("table_1", "table_2"), "vintage")
    t1, t2 = (record[k] for k in ("table_1", "table_2"))
    for table in (t1, t2):
        _fields(table, COUNTIES, "county and statewide rows")
    rows = {key: _county(t1[key], t2[key], month_count) for key in COUNTIES}
    county_vs_state = _reconcile_statewide(t1, t2, month_count)
    if any(any(v.values()) if isinstance(v, dict) else v for v in county_vs_state.values()):
        raise ValueError("published statewide columns do not reconcile to displayed county rows")
    return {
        "rows": rows,
        "sum_nonstatewide_rows_minus_published_statewide_by_column": county_vs_state,
    }


def _comparison(old, new):
    result = {}
    for key in COUNTIES:
        a, b = old["rows"][key], new["rows"][key]
        t1a, t1b = a["table_1_displayed"], b["table_1_displayed"]
        t2a, t2b = a["table_2_displayed"], b["table_2_displayed"]
        monthly_a, monthly_b = t1a["monthly_dismissals"], t1b["monthly_dismissals"]
        shared = {k: monthly_b[k]-monthly_a[k] for k in MONTHS[:-1]}
        dpub = t1b["published_roberts_dismissals"]-t1a["published_roberts_dismissals"]
        dmonthly = sum(monthly_b.values())-sum(monthly_a.values())
        residual = b["reconciliation"]["sum_monthly_cells_minus_published_dismissals"] - (
            a["reconciliation"]["sum_monthly_cells_minus_published_dismissals"])
        if dmonthly != sum(shared.values())+monthly_b["august"] or dmonthly-dpub != residual:
            raise ValueError("month-count vintage delta does not reconcile")
        result[key] = {
            "total_exits_change": t1b["total_exits"]-t1a["total_exits"],
            "published_dismissal_total_change": dpub,
            "other_list_exits_residual_change": b["derived"]["other_list_exits_residual"]
                                               - a["derived"]["other_list_exits_residual"],
            "shared_displayed_month_cells_change": shared,
            "sum_of_shared_month_cells_changes": sum(shared.values()),
            "august_cell_as_reported_in_august_vintage": monthly_b["august"],
            "august_cell_minus_published_total_change": monthly_b["august"]-dpub,
            "sum_monthly_cells_change": dmonthly,
            "change_in_month_cell_sum_minus_published_total_residual": residual,
            "refiles_change": t2b["refiles"]-t2a["refiles"],
            "listed_refiles_at_close_change": (t2b["refiles_on_unrepresented_list_at_close"]
                                             - t2a["refiles_on_unrepresented_list_at_close"]),
            "not_listed_refiles_at_close_change": (b["derived"]["refiles_not_on_list_at_close_complement"]
                                                - a["derived"]["refiles_not_on_list_at_close_complement"]),
        }
    return result


def _verify_raw(source_dir, doc):
    for label, receipt in doc["sources"].items():
        raw = (source_dir / receipt["file"]).read_bytes()
        if len(raw) != receipt["bytes"] or sha256(raw).hexdigest() != receipt["sha256"]:
            raise ValueError(f"pinned publisher PDF byte mismatch: {label}")
        if label == "oversight_audit":
            continue  # This source is context, not an input to either case table.
        page = str(receipt["physical_pdf_page"])
        data = subprocess.run(["pdftotext", "-f", page, "-l", page, "-layout", "-", "-"],
                              input=raw, capture_output=True, check=True).stdout.decode("utf-8")
        if parse_tables(data, receipt["month_count"]) != doc["vintages"][label]:
            raise ValueError(f"raw case tables do not match the normalized transcription: {label}")


def evaluate(doc):
    _fields(doc, ("schema", "sources", "vintages"), "normalized inputs")
    if doc["schema"] != "oregon-opdc-roberts-case-tables-v1":
        raise ValueError("unexpected normalized schema")
    _fields(doc["sources"], ("july_2026", "august_2026", "oversight_audit"), "publisher receipts")
    _fields(doc["vintages"], ("july_2026", "august_2026"), "release vintages")
    releases = {key: _vintage(doc["vintages"][key], n)
                for key, n in (("july_2026", 6), ("august_2026", 7))}
    return {
        "schema": "institutional-lab/oregon-opdc-roberts-case-vintages-v1",
        "sources": doc["sources"],
        "releases": releases,
        "august_minus_july_published_snapshot_comparison": _comparison(*releases.values()),
        "interpretation": [
            "OPDC Tables 1 and 2 report cases, not unique people. The closing stock here is only among reported Roberts refiles, "
            "not all unrepresented people or cases statewide.",
            "Published cumulative dismissal totals and displayed month columns are retained separately. Their discrepancies "
            "are not silently repaired. Differences of successive publications are not matched flows or revisions of individually linked cases.",
            "Table 2 dash cells are retained as null (printed dash, not a numeric cell); summing printed numeric cells separately "
            "reconciles to the printed refiling totals. Percentages printed in the tables remain distinct from exact fractions.",
            "Other exits are only accounting complements of the published dismissal counts, not identified service. Not on the closing "
            "unrepresented list is not an observation of an appointment, case outcome, service quality, or counsel effectiveness.",
            "Conditional sharp bound among reported refiles: assume any listed case is not effectively represented at the same snapshot, "
            "and impose no further restriction on the complement. Then any 0 through not-listed case count is compatible in this "
            "binary allocation model. The flags neither validate the assumption nor measure actual effective counsel; no empirical "
            "effective-counsel rate or causal claim is made.",
            "The separate statewide oversight audit discusses service-quality measurement and is pinned as context only, not a case join.",
        ],
    }


def build(verify_source_dir=None):
    raw = INPUT.read_bytes()
    if sha256(raw).hexdigest() != INPUT_SHA256:
        raise ValueError("normalized input SHA256 mismatch")
    doc = json.loads(raw)
    report = evaluate(doc)
    if verify_source_dir is not None:
        _verify_raw(Path(verify_source_dir), doc)
    return {**report, "normalized_input_sha256": INPUT_SHA256, "normalized_input_bytes": len(raw)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-source-dir", type=Path, help="directory containing july.pdf, august.pdf, audit.pdf")
    parser.add_argument("--output", type=Path, help="write a new file instead of stdout")
    args = parser.parse_args()
    if args.output is not None and os.path.lexists(args.output):
        parser.error("refusing to overwrite an existing file")
    text = json.dumps(build(args.verify_source_dir), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(text)


if __name__ == "__main__":
    main()
