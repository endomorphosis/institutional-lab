"""ETA 9050 administrative payment-week latency, conditional on payment issued."""
import argparse
import calendar
import csv
from fractions import Fraction
import hashlib
import io
import json
from pathlib import Path

SOURCE_URL = "https://oui.doleta.gov/unemploy/csv/ar9050.csv"
SOURCE_SHA256 = "a6578015cb825214a975f269b851d61be5906adbf36a97cc0fa54b82b3119459"
YEARS = (2019, 2020, 2024, 2025)
STATES = tuple("AK AL AR AZ CA CO CT DC DE FL GA HI IA ID IL IN KS KY LA MA MD ME MI MN MO MS MT NC ND NE NH NJ NM NV NY OH OK OR PA RI SC SD TN TX UT VA VT WA WI WV WY".split())
GROUPS = {"intrastate": 2, "interstate": 6}
BINS = ((0, 7), *((first, first+6) for first in range(8, 65, 7)), (71, None))
CUTOFFS = (14, 21, 28, 30, 35, 42, 70)
KEYS = tuple((y, st, g) for y in YEARS for st in STATES for g in GROUPS)
COLS = ("year", "state", "claim_class", "total",
        "le7", *(f"d{l}_{r}" for l, r in BINS[1:-1]), "gt70")
DEFAULT_EXTRACT = Path(__file__).with_name("annual_state_histograms.csv")


def _int(x):
    if not x or not x.isascii() or not x.isdecimal():
        raise ValueError("required ETA count is not a nonnegative integer")
    return int(x)


def extract(raw):
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("raw ETA 9050 digest differs from the retained vintage")
    reader = csv.DictReader(io.StringIO(raw.decode("ascii"), newline=""), strict=True)
    if reader.fieldnames != ["st", "rptdate", *(f"c{i}" for i in range(1, 97))]:
        raise ValueError("unexpected ETA 9050 schema")
    aggregates = {key: [0]*12 for key in KEYS}
    seen = set()
    for r in reader:
        date, st = r["rptdate"], r["st"]
        if not date or date[:4] not in {str(y) for y in YEARS} or st not in STATES:
            continue
        year, month = int(date[:4]), int(date[5:7])
        if date != f"{year}-{month:02}-{calendar.monthrange(year, month)[1]:02}":
            raise ValueError("invalid month-end report period")
        key = year, month, st
        if key in seen:
            raise ValueError("duplicate selected state-month")
        seen.add(key)
        for group, offset in GROUPS.items():
            total, *bins = [_int(r[f"c{offset+8*j}"]) for j in range(12)]
            if sum(bins) != total:
                raise ValueError("selected state-month histogram does not match its total")
            record = aggregates[year, st, group]
            for i, n in enumerate((total, *bins)):
                record[i] += n
    if len(seen) != len(YEARS)*12*len(STATES):
        raise ValueError("incomplete state-month frame")
    return {key: tuple(v) for key, v in aggregates.items()}


def export(records):
    out = io.StringIO(newline="")
    w = csv.writer(out, lineterminator="\n")
    w.writerow(COLS)
    for key in KEYS:
        w.writerow((*key, *records[key]))
    return out.getvalue()


def load(path):
    with path.open(newline="") as f:
        reader = csv.reader(f, strict=True)
        if tuple(next(reader, ())) != COLS:
            raise ValueError("wrong compact ETA histogram schema")
        data = {}
        for row in reader:
            if len(row) != len(COLS):
                raise ValueError("malformed compact histogram")
            y, st, group, *values = row
            key = _int(y), st, group
            if key in data:
                raise ValueError("duplicated compact histogram")
            total, *bins = map(_int, values)
            if sum(bins) != total:
                raise ValueError("compact histogram does not match its total")
            data[key] = tuple([total, *bins])
    if tuple(data) != KEYS:
        raise ValueError("compact histogram must match the complete canonical frame")
    return data


def late_counts(counts, cutoff):
    """Sharp number strictly after cutoff for integer-valued binned durations."""
    if (type(cutoff) is not int or cutoff < 0 or len(counts) != len(BINS)
        or any(type(x) is not int or x < 0 for x in counts)):
        raise ValueError("nonnegative integer counts and cutoff required")
    low = sum(n for n, (left, _) in zip(counts, BINS) if left > cutoff)
    high = sum(n for n, (_, right) in zip(counts, BINS) if right is None or right > cutoff)
    return low, high


def _rates(record, cutoff):
    if record[0] <= 0:
        raise ValueError("no issued payments for requested rate")
    return tuple(Fraction(n, record[0]) for n in late_counts(record[1:], cutoff))


def _difference(a, b):
    return a[0]-b[1], a[1]-b[0]


def _text(values):
    return [str(v) for v in values]


def build(data):
    mix = {st: sum(data[2019, st, g][0] for g in GROUPS) for st in STATES}
    reference = sum(mix.values())
    annual = {}
    rates = {}
    for y in YEARS:
        annual[str(y)] = {}
        for g in GROUPS:
            by_state = {st: data[y, st, g] for st in STATES}
            total, *bins = summed = tuple(map(sum, zip(*by_state.values())))
            if not total:
                raise ValueError("no issued payments")
            panel = dict(first_payments=total, duration_histogram=bins, deadlines={})
            for t in CUTOFFS:
                b = _rates(summed, t)
                state_bounds = {st: _rates(row, t) for st, row in by_state.items()}
                std = tuple(sum(mix[st]*state_bounds[st][i] for st in STATES)/reference
                            for i in (0, 1))
                rates[y, g, t] = b, std
                panel["deadlines"][str(t)] = dict(late_count_bounds=list(late_counts(bins, t)),
                    observed_mix_fraction=_text(b), fixed_2019_state_mix_fraction=_text(std))
            annual[str(y)][g] = panel
    def contrast(lhs, rhs):
        effects = {}
        for t in CUTOFFS:
            rr = rates[lhs + (t,)]
            bb = rates[rhs + (t,)]
            effects[str(t)] = dict(observed_mix_fraction_difference=_text(_difference(rr[0], bb[0])),
                                  fixed_2019_state_mix_fraction_difference=_text(_difference(rr[1], bb[1])))
        return effects
    changes = {str(y): {g: contrast((y,g), (2019,g)) for g in GROUPS} for y in YEARS[1:]}
    gaps = {str(y): contrast((y, "interstate"), (y, "intrastate")) for y in YEARS}
    return dict(schema="institutional-lab/eta9050-issued-payment-lapse/v1", source_url=SOURCE_URL,
                source_sha256=SOURCE_SHA256, compact_sha256=hashlib.sha256(export(data).encode()).hexdigest(),
                selected_state_months=len(STATES)*len(YEARS)*12,
                fixed_mix_reference="2019 combined intrastate plus interstate UI first payments by state",
                claim_class="state UI only; c2/c6 and their matching duration bins, excluding Workshare",
                clock="days after first compensable week end, conditional on first payment issued in report year",
                bins=[list(b) for b in BINS], years=annual, contrast_vs_2019=changes,
                interstate_minus_intrastate=gaps, empirical_data_used=True, whole_society_validated=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="exact frozen-vintage raw ar9050.csv")
    parser.add_argument("--emit-extract", action="store_true", help="emit canonical histogram CSV instead")
    args = parser.parse_args()
    data = extract(args.source.read_bytes()) if args.source else load(DEFAULT_EXTRACT)
    if args.emit_extract:
        print(export(data), end="")
    else:
        print(json.dumps(build(data), indent=2, sort_keys=True))
