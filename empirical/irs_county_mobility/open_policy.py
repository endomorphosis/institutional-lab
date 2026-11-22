"""Exact one-window sensitivity, not a calibrated policy response."""
from fractions import Fraction as Q
import json
from pathlib import Path

DEVELOPMENT = Path(__file__).with_name("development.json")
OUTSIDE = "outside"


def complete(counties, outside_stayers):
    """Complete observed cells with one explicitly unobserved count."""
    sites = set(counties)
    if len(sites) != 3 or OUTSIDE in sites:
        raise ValueError("Expected three distinct named counties")
    if type(outside_stayers) is not int or outside_stayers < 0:
        raise ValueError("Outside stayers must be a nonnegative integer")
    endpoints = sites | {OUTSIDE}
    rows = {}
    for site, record in counties.items():
        r = dict(record["outgoing"])
        c = record["incoming"]
        for entries, total in ((r, "origin_total"), (c, "destination_total")):
            if (set(entries) != endpoints
                    or any(type(x) is not int or x < 0 for x in entries.values())
                    or sum(entries.values()) != record[total]):
                raise ValueError("Invalid directional partition")
        if r[site] != record["stay"]:
            raise ValueError("Conflicting diagonal")
        rows[site] = r
    if any(rows[i][j] != counties[j]["incoming"][i] for i in sites for j in sites):
        raise ValueError("Conflicting inbound and outbound counts")
    rows[OUTSIDE] = {j: counties[j]["incoming"][OUTSIDE] for j in counties}
    rows[OUTSIDE][OUTSIDE] = outside_stayers
    return rows


def shift(rows, focal, multiplier):
    """Hold every origin fixed; reweight only the focal destination."""
    if focal not in rows or focal == OUTSIDE:
        raise ValueError("Focal destination must be a named county")
    if not isinstance(multiplier, (int, Q)) or isinstance(multiplier, bool) or multiplier <= 0:
        raise ValueError("Use a positive exact odds multiplier")
    result = {}
    for i, row in rows.items():
        weighted = {j: Q(n) * (multiplier if j == focal else 1) for j, n in row.items()}
        denominator = sum(weighted.values())
        mass = sum(row.values())
        result[i] = {j: n * mass / denominator if mass else Q(0)
                     for j, n in weighted.items()}
    return result


def metrics(rows, focal):
    inside = tuple(i for i in rows if i != OUTSIDE)
    start = sum(rows[focal].values())
    retained = rows[focal][focal]
    internal_in = sum(rows[i][focal] for i in inside if i != focal)
    exterior_in = rows[OUTSIDE][focal]
    exterior_out = sum(rows[i][OUTSIDE] for i in inside)
    exterior_in_total = sum(rows[OUTSIDE][j] for j in inside)
    return dict(focal_start=start, focal_stay=retained,
                focal_departures=start-retained, focal_outside_departures=rows[focal][OUTSIDE],
                focal_internal_arrivals=internal_in, focal_outside_arrivals=exterior_in,
                focal_end=retained+internal_in+exterior_in,
                panel_start=sum(sum(rows[i].values()) for i in inside),
                panel_end=sum(sum(rows[i][j] for i in rows) for j in inside),
                panel_arrivals=exterior_in_total, panel_departures=exterior_out)


def policy_frontier(counties, focal, multiplier, premium):
    """Owner gets 1 per endpoint after reform or 1+premium after extraction."""
    if not isinstance(multiplier, Q) or not 0 < multiplier < 1:
        raise ValueError("Need a disamenity with exact multiplier in (0, 1)")
    if not isinstance(premium, Q) or premium < 0:
        raise ValueError("Need a nonnegative exact receipt premium")
    rows = complete(counties, 0)
    base = metrics(rows, focal)["focal_end"]
    changed = metrics(shift(rows, focal, multiplier), focal)
    a = rows[OUTSIDE][focal]
    b = sum(rows[OUTSIDE].values()) - a
    fixed = changed["focal_end"] - changed["focal_outside_arrivals"]
    limit = fixed + multiplier * a
    highest = changed["focal_end"]
    if not 0 < limit <= highest:
        raise ValueError("Need positive focal endpoints")
    target = Q(base)/(1+premium)
    tie = None
    if highest == limit:
        region = ("all_extract" if highest > target else
                  "all_reform" if highest < target else "all_tie")
    elif target >= highest:
        region = "tie_at_zero_else_reform" if target == highest else "all_reform"
    elif target <= limit:
        region = "all_extract"  # equality at the unattained limit is not a finite tie
    else:
        # External contribution = k*a + k*(1-k)*a**2 / (s+b+k*a).
        tie = multiplier*(1-multiplier)*a*a/(target-limit) - b - multiplier*a
        region = "extract_below_reform_above"
    return dict(choice_region=region, continuous_stayers_tie=tie,
                premium_tie_at_zero=Q(base)/highest-1,
                premium_tie_in_limit=Q(base)/limit-1,
                endpoint_at_zero=highest, endpoint_in_limit=limit)


def evaluate():
    counties = json.loads(DEVELOPMENT.read_text())["counties"]
    outside_arrivals = sum(r["incoming"][OUTSIDE] for r in counties.values())
    premium = Q(3, 200)
    runs = []
    for focal in sorted(counties):
        for k in (Q(1, 2), Q(9, 10)):
            frontier = policy_frontier(counties, focal, k, premium)
            for s in (0, outside_arrivals, 10*outside_arrivals):
                rows = complete(counties, s)
                baseline = metrics(rows, focal)
                extraction = metrics(shift(rows, focal, k), focal)
                gap = (1+premium)*extraction["focal_end"]-baseline["focal_end"]
                runs.append(dict(focal=focal, multiplier=k, exterior_stayers=s,
                                 frontier=frontier, reform=baseline, extraction=extraction,
                                 extraction_receipt_advantage=gap,
                                 choice="extract" if gap > 0 else "reform" if gap < 0 else "tie"))
    return dict(schema="institutional-lab/irs-open-policy-sensitivity/v1",
                data_wave="2022–2023 development only", window="one stylized endpoint",
                unit="matched-return mass, not residents",
                premium=premium, runs=runs)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True, default=str))
