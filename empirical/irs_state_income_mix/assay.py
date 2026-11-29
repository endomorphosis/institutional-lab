"""Same-frame return and AGI balance comparison in IRS domestic state flows."""
import argparse
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
import json
from pathlib import Path

ROOT = "https://www.irs.gov/pub/irs-soi/"
SHA = {
    "2223": {
        "in": "ea95debe27153e2a60aeb67e386250ad67d3ebe7ce226e02b540ca9b7ab01d73",
        "out": "59d594df259ecb5b97ec832f8e4069bca4b8fce56e989d44ce511f3151332ceb",
    },
    "2324": {
        "in": "da98fc3bf695ab6da8215f0e60f6345b40163def055da0fa910a2a5aa5c54224",
        "out": "362b99905718aa09207d6e8b63dae4d063fde730a99ea79294ad4963cdc2119a",
    },
}
FIPS = set("01 02 04 05 06 08 09 10 11 12 13 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56".split())


def read_table(raw, direction):
    center, end = {"in": ("y2", "y1"), "out": ("y1", "y2")}[direction]
    margins, routes = {}, {}
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))):
        r = {k.lower(): v for k, v in row.items()}
        key = r[f"{center}_statefips"]
        other = r[f"{end}_statefips"]
        if key not in FIPS:
            continue
        if other == "97" and r[f"{end}_state_name"].endswith("Total Migration-US"):
            if key in margins:
                raise ValueError("duplicate domestic margin")
            margins[key] = (r[f"{end}_state"], *(int(r[k]) for k in ("n1", "n2", "agi")))
            if min(margins[key][1:]) <= 0:
                raise ValueError("nonpositive domestic margin")
        if other in FIPS and key != other:
            edge = (r["y1_statefips"], r["y2_statefips"])
            if edge in routes:
                raise ValueError("duplicate named route")
            routes[edge] = tuple(int(r[k]) for k in ("n1", "n2", "agi"))
    if set(margins) != FIPS:
        raise ValueError("incomplete domestic frame")
    return margins, routes


def components(count_in, count_out, income_in, income_out):
    """Exact midpoint decomposition of income flow, in source $1,000 units."""
    a, b = F(income_in, count_in), F(income_out, count_out)
    return ((count_in-count_out)*(a+b)/2, (a-b)*(count_in+count_out)/2)


def summarize(incoming, outgoing):
    i, ir = incoming
    o, outr = outgoing
    if ir != outr:
        raise ValueError("the published directional route copies disagree")
    full = []
    for key in sorted(i):
        label, ni, pi, ai = i[key]
        olab, no, po, ao = o[key]
        if olab != label:
            raise ValueError("endpoint state names disagree")
        nv, na = ni-no, ai-ao
        volume, mix = components(ni, no, ai, ao)
        if volume+mix != na:
            raise ArithmeticError("AGI decomposition does not close")
        full.append(dict(state=label, returns=[ni, no], persons=[pi, po], agi_thousands=[ai, ao],
                         net_returns=nv, net_agi_thousands=na, income_volume_term=volume,
                         income_per_return_term=mix, opposite_sign=nv*na < 0))
    return dict(states=len(full), published_named_routes=len(ir),
                unlisted_directed_state_pairs=len(FIPS)*(len(FIPS)-1)-len(ir),
                both_directions_domestic_totals=dict(
                    returns=[sum(r["returns"][j] for r in full) for j in range(2)],
                    persons=[sum(r["persons"][j] for r in full) for j in range(2)],
                    agi_thousands=[sum(r["agi_thousands"][j] for r in full) for j in range(2)]),
                positive_returns_negative_agi=[r["state"] for r in full if r["net_returns"] > 0 > r["net_agi_thousands"]],
                negative_returns_positive_agi=[r["state"] for r in full if r["net_returns"] < 0 < r["net_agi_thousands"]],
                endpoints=full)


def report(folder):
    waves = {}
    for year, checksums in SHA.items():
        views = {}
        for d, hashcode in checksums.items():
            raw = (folder / f"state{d}flow{year}.csv").read_bytes()
            if sha256(raw).hexdigest() != hashcode:
                raise ValueError(f"IRS source digest mismatch for {year} {d}")
            views[d] = read_table(raw, d)
        waves[year] = summarize(views["in"], views["out"])
    both = set(r["state"] for r in waves["2223"]["endpoints"] if r["opposite_sign"])
    both.intersection_update(r["state"] for r in waves["2324"]["endpoints"] if r["opposite_sign"])
    return dict(schema="institutional-lab/irs-state-mobility-income-mix/v1",
                sources={ROOT+f"state{d}flow{y}.csv":s for y,ds in SHA.items() for d,s in ds.items()},
                flow_units=["matched returns", "individuals as published", "year-two reported AGI in thousands of dollars"],
                sign_disagreement_in_both_waves=sorted(both), waves=waves)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_folder", type=Path)
    args = p.parse_args()
    print(json.dumps(report(args.source_folder), sort_keys=True, indent=2, default=str))
