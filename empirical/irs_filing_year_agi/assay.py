"""Filing-year sensitivity of net AGI on the IRS gross-migration frame."""
import argparse
import csv
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path

from empirical.irs_route_income_holdout.assay import sign
from empirical.irs_state_income_mix import assay as source

GROSS_SHA = {
    "2223": "a4b5bf4b8224a8bbb89bef2c46f3757f3c65964bea4c45d0582516c729c1c295",
    "2324": "7fed0c19b837096a745fed03e1500d38f115f882d6578e21fa68d19fbaf3c85f",
}
SIDES = ("in", "out")


def rows(raw):
    return ({k.lower(): v for k, v in r.items()}
            for r in csv.DictReader(StringIO(raw.decode("utf-8-sig"))))


def read_gross(raw):
    result = {}
    for row in rows(raw):
        k = row["statefips"]
        if k not in source.FIPS or row["agi_stub"] != "0":
            continue
        if k in result:
            raise ValueError(f"duplicate gross all-age/all-income row: {k}")
        pair = tuple(tuple(int(row[f"{d}flow_{m}_0"]) for m in ("n1", "y1_agi", "y2_agi"))
                     for d in SIDES)
        if any(n <= 0 or y1 == -1 or y2 == -1 for n, y1, y2 in pair):
            raise ValueError(f"nonpositive or suppressed gross cell: {k}")
        result[k] = pair
    if set(result) != source.FIPS:
        raise ValueError("incomplete gross state roster")
    return result


def read_route_frames(raw, direction):
    """Distinct domestic and U.S.-plus-foreign published margins."""
    domestic, _ = source.read_table(raw, direction)
    home, other = {"in": ("y2", "y1"), "out": ("y1", "y2")}[direction]
    combined = {}
    for r in rows(raw):
        k = r[f"{home}_statefips"]
        if (k in source.FIPS and r[f"{other}_statefips"] == "96"
                and r[f"{other}_state_name"].endswith("Total Migration-US and Foreign")):
            if k in combined:
                raise ValueError(f"duplicate combined margin: {k}")
            combined[k] = (int(r["n1"]), int(r["agi"]))
    if set(combined) != source.FIPS:
        raise ValueError("incomplete combined state roster")
    return {k: (v[1], v[3]) for k, v in domestic.items()}, combined


def net(a):
    return a[0]-a[1]


def subtract(p, q):
    return tuple(a-b for a, b in zip(p, q))


def summarize(gross, domestic, combined):
    if not gross or any(set(v) != set(gross) for pair in (domestic, combined) for v in pair):
        raise ValueError("incompatible state rosters")
    endpoints = {}
    for k in sorted(gross):
        n, y1, y2 = zip(*gross[k])
        growth = subtract(y2, y1)
        drift = net(growth)
        b1, b2 = net(y1), net(y2)
        if b2-b1 != drift:
            raise ArithmeticError("cohort balance disagrees with directional change")
        dn, dy = zip(*(view[k] for view in domestic))
        cn, cy = zip(*(view[k] for view in combined))
        endpoints[k] = dict(
            gross_returns=n, gross_agi_y1_thousands=y1, gross_agi_y2_thousands=y2,
            gross_agi_change_thousands=growth, net_returns=net(n), net_agi_y1_thousands=b1,
            net_agi_y2_thousands=b2, net_agi_change_thousands=drift,
            domestic_returns=dn, domestic_agi_y2_thousands=dy,
            combined_returns=cn, combined_agi_y2_thousands=cy,
            gross_minus_domestic_returns=subtract(n, dn),
            gross_minus_domestic_agi_y2_thousands=subtract(y2, dy),
            gross_minus_combined_returns=subtract(n, cn),
            gross_minus_combined_agi_y2_thousands=subtract(y2, cy),
        )

    def where(predicate):
        return [k for k, r in endpoints.items() if predicate(r)]

    def totals(field):
        return tuple(map(sum, zip(*(r[field] for r in endpoints.values()))))

    return dict(
        states=len(endpoints),
        opposite_agi_sign_between_years=where(lambda r: r["net_agi_y1_thousands"]*r["net_agi_y2_thousands"] < 0),
        different_agi_sign_between_years=where(lambda r: sign(r["net_agi_y1_thousands"]) != sign(r["net_agi_y2_thousands"])),
        count_opposes_y1=where(lambda r: r["net_returns"]*r["net_agi_y1_thousands"] < 0),
        count_opposes_y2=where(lambda r: r["net_returns"]*r["net_agi_y2_thousands"] < 0),
        different_gross_and_domestic_y2_agi_sign=where(
            lambda r: sign(r["net_agi_y2_thousands"]) != sign(net(r["domestic_agi_y2_thousands"]))),
        coverage_sums={f: totals(f) for f in (
            "gross_returns", "gross_agi_y1_thousands", "gross_agi_y2_thousands",
            "gross_minus_domestic_returns", "gross_minus_domestic_agi_y2_thousands",
            "gross_minus_combined_returns", "gross_minus_combined_agi_y2_thousands")},
        endpoints=endpoints,
    )


def report(folder):
    hashes = {f"{year}inmigall.csv": h for year, h in GROSS_SHA.items()}
    hashes.update({f"state{d}flow{year}.csv": h for year, ds in source.SHA.items() for d, h in ds.items()})

    def pinned(name):
        raw = (folder/name).read_bytes()
        if sha256(raw).hexdigest() != hashes[name]:
            raise ValueError(f"source digest mismatch: {name}")
        return raw

    waves = {}
    for year in GROSS_SHA:
        gross = read_gross(pinned(f"{year}inmigall.csv"))
        domestic, combined = zip(*(read_route_frames(pinned(f"state{d}flow{year}.csv"), d) for d in SIDES))
        waves[year] = summarize(gross, domestic, combined)
    return dict(
        schema="institutional-lab/irs-filing-year-agi/v1",
        sources={source.ROOT+name: h for name, h in hashes.items()},
        pair_order=["inflow", "outflow"],
        coverage_note="Gross table and state migration margins are different published frames. "
                      "Residuals are descriptive, not missing routes or effects of exclusions.",
        waves=waves,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_folder", type=Path)
    args = p.parse_args()
    print(json.dumps(report(args.source_folder), sort_keys=True, indent=2))
