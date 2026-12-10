"""Audit ORR service periods across four dated public-operator transitions."""
from __future__ import annotations

import argparse
from datetime import date, timedelta
from fractions import Fraction as Q
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import subprocess
from xml.etree import ElementTree as ET
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
NS = {"t": "urn:oasis:names:tc:opendocument:xmlns:table:1.0",
      "o": "urn:oasis:names:tc:opendocument:xmlns:office:1.0"}
DAY = timedelta(days=1)
MONTH = {s: i for i, s in enumerate("January February March April May June July August September October November December".split(), 1)}
COUNTS = ("trains_planned", "trains_full_cancelled", "trains_part_cancelled", "recorded_station_stops")


def pinned(root: Path, name: str, pin: dict) -> bytes:
    data = (root / name).read_bytes()
    if len(data) != pin["bytes"] or hashlib.sha256(data).hexdigest() != pin["sha256"]:
        raise ValueError(f"source mismatch: {name}")
    return data


def page(data: bytes, lo: int, hi: int) -> str:
    return subprocess.run(["pdftotext", "-f", str(lo), "-l", str(hi), "-layout", "-", "-"],
                          input=data, capture_output=True, check=True, timeout=30).stdout.decode()


def transfers(layout: str, aliases: dict) -> dict:
    note = " ".join(layout.split())
    if "transfer of Train Operating Companies into public ownership" not in note:
        raise ValueError("missing public ownership context")
    # The ORR sentence omits the year after c2c; carry the year from
    # the next stated date in the same chronological list (October 2025).
    group = (r"These were South Western Railway Limited on (\d{1,2}) (\w+) (\d{4}), "
             r"c2c Railway Limited on (\d{1,2}) (\w+), GA Trains Limited on (\d{1,2}) (\w+) (\d{4}) "
             r"and WM Trains Limited on (\d{1,2}) (\w+) (\d{4})\.")
    matches = re.findall(group, note)
    if len(matches) != 1:
        raise ValueError("one exact transfer date list required")
    s = matches[0]
    parsed = [(s[0], s[1], s[2]), (s[3], s[4], s[7]), tuple(s[5:8]), tuple(s[8:11])]
    legal = ["South Western Railway Limited", "c2c Railway Limited", "GA Trains Limited", "WM Trains Limited"]
    dates = [date(int(y), MONTH[m], int(d)) for d, m, y in parsed]
    if not dates[0] < dates[1] < dates[2] < dates[3] or dates[0].year != dates[2].year:
        raise ValueError("invalid transfer ordering")
    return {aliases[k]: {"date": dt.isoformat(), "reported_entity": k} for k, dt in zip(legal, dates)}


def calendar(data: bytes, sheet: str, year: str) -> dict:
    with ZipFile(BytesIO(data)) as book:
        root = ET.fromstring(book.read("content.xml"))
    tables = [t for t in root.iterfind(".//t:table", NS) if t.get("{" + NS["t"] + "}name") == sheet]
    if len(tables) != 1:
        raise ValueError("calendar sheet missing or ambiguous")
    out = {}
    for row in tables[0].iterfind(".//t:table-row", NS):
        cells = list(row)[:4]
        if len(cells) != 4:
            continue
        label = "".join(cells[1].itertext()).strip()
        match = re.fullmatch(re.escape(year) + r" \(Period (\d\d)\)", label)
        if not match:
            continue
        vals = [c.get("{" + NS["o"] + "}date-value") for c in cells[2:]]
        if any(v is None or not v.endswith("T00:00:00") for v in vals) or label in out:
            raise ValueError("missing, non-date or duplicate calendar cell")
        out[label] = [date.fromisoformat(v[:10]).isoformat() for v in vals]
    return out


def period_keys(dates: dict, calendar_rows: dict, year: str) -> dict:
    expected = [f"{year} (Period {i:02d})" for i in range(1, 14)]
    if set(expected) != set(calendar_rows):
        raise ValueError("incomplete fiscal calendar")
    intervals = [(date.fromisoformat(calendar_rows[k][0]), date.fromisoformat(calendar_rows[k][1])) for k in expected]
    if any(a > b or (i and intervals[i-1][1] + DAY != a) for i, (a, b) in enumerate(intervals)):
        raise ValueError("noncontiguous fiscal calendar")
    out = {}
    for op, meta in dates.items():
        d = date.fromisoformat(meta["date"])
        matches = [i for i in range(2, 12) if intervals[i][0] == d and intervals[i-1][1] + DAY == d]
        if len(matches) != 1:
            raise ValueError("transfer must align with a period and two-sided coverage")
        i = matches[0]
        out[op] = expected[i-2:i+2]
    return out


def valid_counts(row):
    counts = [row[k] for k in COUNTS]
    if any(type(x) is not int or x < 0 for x in counts) or counts[0] == 0 or counts[1] + counts[2] > counts[0]:
        raise ValueError("invalid train counts")
    return counts


def extract(root: Path, pin: dict) -> dict:
    inputs = {n: pinned(root, n, p) for n, p in pin["files"].items()}
    report = " ".join(page(inputs["quarterly.pdf"], *pin["method_pages"]).split())
    for clause in ("weights full cancellations as one and part cancellations as half",
                   "confirm this at 22:00 the previous evening",
                   "derived by splitting the periodic data according to the number of days"):
        if clause not in report:
            raise ValueError("missing quarterly methods bridge")
    cal = calendar(inputs["periods.ods"], pin["calendar_sheet"], pin["fiscal_year"])
    events = transfers(page(inputs["transfer.pdf"], pin["transfer_page"], pin["transfer_page"]), pin["aliases"])
    keys = period_keys(events, cal, pin["fiscal_year"])
    sub = []
    for r in json.loads(inputs["3167.json"]):
        op, period = r["operator"], r["time_period"]
        if period not in keys.get(op, ()):
            continue
        row = dict(operator=op, period=period, sub_operator=r["sub_operator"],
                   **{k: int(r[k]) for k in COUNTS})
        valid_counts(row)
        sub.append(row)
    sub.sort(key=lambda x: (x["operator"], x["period"], x["sub_operator"]))
    return {"periods": cal, "transfers": events, "sub_operator_rows": sub}


def total(rows):
    if not rows:
        raise ValueError("no sub-operator observations")
    return dict(zip(COUNTS, map(sum, zip(*(valid_counts(r) for r in rows)))))


def rates(row):
    n, f, p, _ = valid_counts(row)
    return Q(f, n), Q(p, n)


def compare(before, after):
    df, dp = [b - a for a, b in zip(rates(before), rates(after))]
    zeros = -df / dp if dp else None
    return {"before": before, "after": after,
            "full_rate_change": str(df), "partial_rate_change": str(dp),
            "weighted_rate_change": {str(w): str(df + w * dp) for w in (Q(0), Q(1, 2), Q(1))},
            "interior_zero_weight": str(zeros) if zeros is not None and 0 < zeros < 1 else None}


def counts_by_side(start: date, stop: date, transfer: date) -> tuple[int, int]:
    """Dates are half-open; transfer day belongs to the new operator."""
    n = (stop - start).days
    if n < 0:
        raise ValueError("negative interval")
    pre = min(n, max(0, (transfer - start).days))
    return pre, n - pre


def quarter(d: date) -> tuple[date, date]:
    m = (d.month-1)//3*3+1
    return date(d.year, m, 1), date(d.year + (m == 10), (m+2) % 12+1, 1)


def render(source: dict, pin: dict) -> dict:
    keys = period_keys(source["transfers"], source["periods"], pin["fiscal_year"])
    hist = {}
    groups = {}
    for r in source["sub_operator_rows"]:
        op, per, sub = r["operator"], r["period"], r["sub_operator"]
        key = (op, per, sub)
        if not sub or per not in keys.get(op, ()) or key in hist:
            raise ValueError("unexpected or duplicate sub-operator row")
        hist[key] = r
        groups.setdefault((op, per), []).append(r)
    audits = {}
    for op, p in keys.items():
        rows = [groups.get((op, k), []) for k in p]
        totals = [total(rs) for rs in rows]
        label_sets = [{r["sub_operator"] for r in rr} for rr in rows]
        if any(s != label_sets[0] for s in label_sets):
            raise ValueError("changed sub-operator coverage within event")
        transfer = date.fromisoformat(source["transfers"][op]["date"])
        ql, qr = quarter(transfer)
        before, after = counts_by_side(ql, qr, transfer)
        ds = [[date.fromisoformat(a) for a in source["periods"][k]] for k in p]
        audits[op] = {"window_periods": p,
                      "last_before_vs_first_after": compare(totals[1], totals[2]),
                      "two_period_pooled": compare(total(rows[0] + rows[1]), total(rows[2] + rows[3])),
                      "period_days": [(b-a).days + 1 for a, b in ds],
                      "calendar_quarter_bounds": [ql.isoformat(), qr.isoformat()],
                      "calendar_quarter_days_pre_post": [before, after],
                      "synthetic_transfer_one_day_later_first_post_period_days_pre_post":
                          list(counts_by_side(ds[2][0], ds[2][1]+DAY, transfer+DAY))}
        if op == "South Western Railway":
            # Q2 contains these first three entire periods and nine days
            # of the fourth; no daily service counts are supplied.
            q_overlap = [(min(qr, b+DAY)-max(ql, a)).days for a, b in ds]
            if q_overlap[:3] != audits[op]["period_days"][:3] or sum(q_overlap) != (qr-ql).days or not (
                    0 < q_overlap[3] < audits[op]["period_days"][3]):
                raise ValueError("unexpected first calendar quarter coverage")
            n0, n1, n2, n3 = [x["trains_planned"] for x in totals]
            p0 = n0+n1
            qpost = Q(n2)+Q(n3*q_overlap[3], audits[op]["period_days"][3])
            audits[op]["illustrative_quarter_train_exposure"] = {
                "whole_pre_planned": p0, "whole_post_planned": n2, "partial_post_period_planned_total": n3,
                "partial_days_in_quarter": q_overlap[3], "partial_period_days": audits[op]["period_days"][3],
                "post_share_days_prorated_planned": str(qpost/(p0+qpost)),
                "post_share_without_daily_counts": [str(Q(n2,p0+n2)), str(Q(n2+n3,p0+n2+n3))],
                "actual_quarter_train_share_observed": False}
    return {"source_pin": pin, "source": source, "events": audits,
            "boundaries": {"causal_ownership_effect": False, "actual_passenger_exposure": False,
                           "reproduces_published_quarterly_statistics": False, "changes_model_defaults": False}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sources", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    pin = json.loads((HERE / "sources.json").read_text())
    source = extract(args.sources, pin) if args.sources else json.loads((HERE / "report.json").read_text())["source"]
    out = json.dumps(render(source, pin), indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(out)
    else:
        print(out, end="")


if __name__ == "__main__":
    main()
