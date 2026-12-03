"""Reconstruct aggregate concurrency from a pinned ERCOT workbook (standard library only)."""

import argparse
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile


SOURCE_SHA256 = "dc6b650b12b0a608d3154308a6f52877ddce9871ec59a1546865bbbabf28308c"
SOURCE_URL = "https://www.ercot.com/files/docs/2021/03/12/Unit_Outage_Data_20210312.xlsx"
SHEET = "OutageData"
START = date(2021, 2, 10)
END = date(2021, 2, 20)
DAY = 24 * 60
HEADER = (
    "STATION", "STATION LONG NAME", "UNIT NAME", "SEASONAL MAX MW (HSL)",
    "AVAILABLE MW AFTER OUTAGE/DERATE", "MW REDUCTION FROM OUTAGE/DERATE", "FUEL TYPE",
    "START", "END", "RESOURCE ENTITY", "COUNTY",
)
_RID = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"


def _check(condition, message):
    if not condition:
        raise ValueError(message)


@dataclass(frozen=True)
class Incident:
    station: str
    unit: str
    start: int  # minutes relative to benchmark start, no time-zone conversion
    end: int
    reduction_mw: int

    def __post_init__(self):
        _check(all(type(x) is str and x and x == x.strip() for x in (self.station, self.unit)),
               "invalid source reporting key")
        _check(type(self.start) is int and type(self.end) is int and self.start < self.end,
               "invalid incident interval")
        _check(type(self.reduction_mw) is int and self.reduction_mw >= 0, "invalid MW reduction")


def _serial_minute(value):
    """Read a 1900-date-system serial, accepting only near-exact whole minutes."""
    value = Fraction(value) * DAY
    nearest = round(value)
    _check(abs(value - nearest) <= Fraction(1, 10**6), "timestamp not on a source minute")
    return nearest - (START - date(1899, 12, 30)).days * DAY


def _workbook_rows(raw):
    """Read fixed-release XLSX content without evaluating formulas or writing files."""
    with ZipFile(BytesIO(raw)) as book:
        meta = ElementTree.fromstring(book.read("xl/workbook.xml"))
        properties = meta.find("{*}workbookPr")
        _check(properties is not None and properties.get("date1904") in (None, "0", "false"),
               "expected Excel 1900 date system")
        sheets = [s for s in meta.findall("{*}sheets/{*}sheet") if s.get("name") == SHEET]
        _check(len(sheets) == 1, "expected one OutageData worksheet")
        rels = ElementTree.fromstring(book.read("xl/_rels/workbook.xml.rels"))
        locations = [r.get("Target") for r in rels if r.get("Id") == sheets[0].get(_RID)]
        _check(locations == ["worksheets/sheet2.xml"], "unexpected OutageData relationship")
        shared = ElementTree.fromstring(book.read("xl/sharedStrings.xml"))
        text = ["".join(t.text or "" for t in row.findall(".//{*}t")) for row in shared.findall("{*}si")]
        data = ElementTree.fromstring(book.read("xl/" + locations[0]))
    for index, row in enumerate(data.findall("{*}sheetData/{*}row"), 1):
        _check(row.get("r") == str(index), "nonsequential worksheet rows")
        _check(len(row) == len(HEADER), "unexpected worksheet row width")
        parsed = []
        for column, cell in zip("ABCDEFGHIJK", row):
            value = cell.find("{*}v")
            _check(cell.get("r") == f"{column}{index}" and value is not None and value.text is not None
                   and cell.find("{*}f") is None, "unexpected/out-of-position XLSX cell")
            kind = cell.get("t", "n")
            if kind == "s":
                pointer = int(value.text)
                _check(0 <= pointer < len(text), "invalid shared string reference")
                parsed.append(text[pointer])
            else:
                _check(kind == "n", "unexpected XLSX value kind")
                parsed.append(Fraction(value.text))
        yield parsed


def parse_workbook(raw):
    rows = iter(_workbook_rows(raw))
    _check(tuple(next(rows, ())) == HEADER, "unexpected outage header")
    result = []
    for row in rows:
        _check(all(type(row[i]) is str and row[i] for i in (0, 1, 2, 6, 9, 10)),
               "missing expected workbook text")
        _check(all(type(row[i]) is Fraction and row[i].denominator == 1 and row[i] >= 0 for i in (3, 4, 5))
               and row[3] - row[4] == row[5], "invalid as-reported reduction fields")
        _check(type(row[7]) is Fraction and type(row[8]) is Fraction, "expected numeric Excel timestamps")
        result.append(Incident(row[0], row[2], _serial_minute(row[7]), _serial_minute(row[8]), int(row[5])))
    _check(bool(result), "no incident rows")
    return result


def union_intervals(intervals):
    """Merge overlaps and touching intervals; strict gaps stay open."""
    merged = []
    for start, end in sorted(intervals):
        _check(type(start) is int and type(end) is int and start < end, "invalid interval")
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _display(value):
    if value is None:  # Pair probability undefined for fewer than two listed keys.
        return None
    v = Fraction(value)
    with localcontext() as ctx:
        ctx.prec = 50
        return {"fraction": str(v), "decimal_rounded_9dp": f"{Decimal(v.numerator) / Decimal(v.denominator):.9f}"}


def _moments(observed_counts, unit_minutes):
    length = len(observed_counts)
    first, second = sum(observed_counts), sum(x*x for x in observed_counts)
    _check(first == sum(unit_minutes), "unit exposure and concurrency first moments mismatch")
    p = [Fraction(minutes, length) for minutes in unit_minutes]
    mean = Fraction(first, length)
    observed_second = Fraction(second, length)
    independent_var = sum((x*(1-x) for x in p), Fraction(0))
    independent_second = independent_var + mean*mean
    return {
        "first_sum": first, "second_sum": second, "mean": mean,
        "observed_second": observed_second, "independent_second": independent_second,
        "observed_variance": observed_second - mean*mean, "independent_variance": independent_var,
    }


def _record_moments(mean, second, units):
    return {
        "mean": _display(mean), "variance": _display(second - mean*mean),
        "second_raw_moment": _display(second),
        "second_factorial_moment": _display(second - mean),
        "expected_affected_unordered_pair_count": _display((second - mean) / 2),
        "both_affected_uniform_distinct_pair": _display((second-mean) / (units*(units-1)) if units >= 2 else None),
    }


def analyze(incidents, *, days):
    """Aggregate read-only interval accounting for fixed 1,440-minute civil days."""
    _check(type(days) is int and days > 0, "invalid day count")
    length = days * DAY
    by_key = {}
    positive_rows = zero_rows = positive_outside = positive_right_clip = positive_left_clip = 0
    positive_under_two_hours = raw_positive_minutes = 0
    for inc in incidents:
        _check(type(inc) is Incident, "expected incident records")
        key = (inc.station, inc.unit)
        selected = by_key.setdefault(key, [])
        if inc.reduction_mw == 0:
            zero_rows += 1
            continue
        positive_rows += 1
        positive_under_two_hours += inc.end - inc.start < 120
        start, end = max(0, inc.start), min(length, inc.end)
        if start >= end:
            positive_outside += 1
            continue
        positive_right_clip += inc.end > length
        positive_left_clip += inc.start < 0
        raw_positive_minutes += end - start
        selected.append((start, end))

    units = len(by_key)
    _check(units > 0, "empty reporting cohort")
    unions = [union_intervals(key_rows) for key_rows in by_key.values()]
    deltas = [0] * (length + 1)
    per_day = [[0] * units for _ in range(days)]
    for i, spans in enumerate(unions):
        for start, end in spans:
            deltas[start] += 1
            deltas[end] -= 1
            for d in range(start//DAY, (end-1)//DAY + 1):
                per_day[d][i] += min(end, (d+1)*DAY) - max(start, d*DAY)
    counts = []
    current = 0
    for delta in deltas[:-1]:
        current += delta
        _check(0 <= current <= units, "invalid sweep count")
        counts.append(current)
    _check(current + deltas[-1] == 0, "unclosed interval sweep")

    days_m = [_moments(counts[d*DAY:(d+1)*DAY], margins) for d, margins in enumerate(per_day)]
    margins_full = [sum(per_day[d][i] for d in range(days)) for i in range(units)]
    total = _moments(counts, margins_full)
    mean = total["mean"]
    _check(sum(m["mean"] for m in days_m) / days == mean, "daily means do not preserve pooled mean")
    mix_second = sum(m["independent_second"] for m in days_m) / days
    observed_within = sum(m["observed_variance"] for m in days_m) / days
    independent_within = sum(m["independent_variance"] for m in days_m) / days
    between = sum((m["mean"]-mean)**2 for m in days_m) / days
    _check(observed_within + between == total["observed_variance"]
           and independent_within + between == mix_second - mean*mean,
           "within/between-day variance decomposition mismatch")
    return {
        "coverage": {
            "input_rows": positive_rows + zero_rows, "listed_reporting_keys": units,
            "keys_with_in_window_positive_reduction": sum(bool(spans) for spans in unions),
            "positive_reduction_rows": positive_rows, "zero_reduction_rows_ignored": zero_rows,
            "positive_rows_under_two_hours_source_duration": positive_under_two_hours,
            "positive_rows_clipped_at_right": positive_right_clip,
            "positive_rows_clipped_at_left": positive_left_clip,
            "positive_rows_wholly_outside": positive_outside,
            "union_segments": sum(map(len, unions)),
            "clipped_positive_row_minutes_before_union": raw_positive_minutes,
            "affected_key_minutes_after_union": total["first_sum"],
            "overlap_key_minutes_removed": raw_positive_minutes - total["first_sum"],
        },
        "minutes_observed": length,
        "observed_min_count": min(counts), "observed_max_count": max(counts),
        "observed_count_squared_minute_sum": total["second_sum"],
        "whole_window": {
            "observed": _record_moments(mean, total["observed_second"], units),
            "pooled_independence": _record_moments(mean, total["independent_second"], units),
            "civil_day_mixture_independence": _record_moments(mean, mix_second, units),
            "observed_minus_day_mixture_variance": _display(total["observed_second"] - mix_second),
        },
        "variance_decomposition": {
            "between_day_mean_variance_shared_by_observed_and_day_mixture": _display(between),
            "average_observed_within_day_variance": _display(observed_within),
            "average_independent_within_day_variance": _display(independent_within),
        },
        "day_rows": [{
            "day_index": d, "minutes": DAY, "affected_key_minutes": m["first_sum"],
            "observed": _record_moments(m["mean"], m["observed_second"], units),
            "independence": _record_moments(m["mean"], m["independent_second"], units),
        } for d, m in enumerate(days_m)],
    }


def evaluate(path):
    raw = Path(path).read_bytes()
    _check(sha256(raw).hexdigest() == SOURCE_SHA256, "frozen ERCOT workbook SHA256 mismatch")
    days = (END - START).days
    incidents = parse_workbook(raw)
    _check(all(0 <= inc.start < days*DAY for inc in incidents), "source incident began outside declared horizon")
    result = analyze(incidents, days=days)
    for row in result["day_rows"]:
        row["source_date"] = (START + timedelta(days=row["day_index"])).isoformat()
    return {
        "schema": "ercot-reported-outage-overlap/v1",
        "source": {"url": SOURCE_URL, "bytes": len(raw), "sha256": SOURCE_SHA256, "worksheet": SHEET,
                   "published": "2021-03-12", "scheduler_capture_as_described": "2021-02-20 12:00"},
        "window": {"source_clock_start_inclusive": f"{START} 00:00",
                   "source_clock_end_exclusive": f"{END} 00:00",
                   "datetime_rule": "1900 Excel serial to nearest whole minute within 1e-6 minute tolerance; "
                                    "retains source clock without timezone conversion"},
        "scope": [
            "Preliminary scheduler submissions for ERCOT generation and energy storage incidents beginning "
            "within the stated horizon. Earlier starts and unreported events are outside coverage; reporting "
            "of incidents shorter than two hours was not required.",
            "A reporting key is station plus unit. Positive MW reductions mark affected time, using a "
            "half-open clipped union per key; zero-valued rows never mark or veto reported positive time. "
            "Reported endpoints are not verified restorations.",
            "Minute totals are unweighted numbers of listed units, not megawatts. No positive report is "
            "not proof of operation, available capacity, or readiness; this is not a fleet outage rate.",
            "Pooled comparison makes indicators independent at whole-window per-key margins; daily "
            "comparison makes them independent at within-day per-key margins, then mixes days by duration. "
            "Neither models intentions or establishes statistical significance or a causal/weather attribution.",
            "Pair probabilities sample two distinct keys uniformly from all listed keys, including keys without "
            "an in-window positive report.",
        ],
        **result,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    rendered = json.dumps(evaluate(args.workbook), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        _check(not (args.output.resolve() == args.workbook.resolve()
                    or (args.output.exists() and args.output.samefile(args.workbook))),
               "output must not overwrite source")
        args.output.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
