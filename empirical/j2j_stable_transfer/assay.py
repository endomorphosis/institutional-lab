"""Chronological stability forecast comparison on frozen OR/WA J2J aggregates."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


SOURCE = Path(__file__).resolve().parents[1] / "j2j_work_flows/or_wa_2024_report.json"
SOURCE_SHA = "766934069e2b7206ee54c18793f8e16219b5ed255597e1580ce4e6eb3a92e841"
QUARTERS = (1, 2, 3, 4)
DESTINATIONS = ("41", "53")
STATES = {"41": "Oregon", "53": "Washington"}
SCOPES = ("same_state", "partner_state")
CLASSES = ("continuous", "brief_nonemployment")
FIELDS = dict(zip(CLASSES, (("EE", "EES"), ("AQHire", "AQHireS")), strict=True))
TRAIN, HOLDOUT = (1, 2), (3, 4)


def read_source(path=SOURCE):
    data = path.read_bytes()
    if sha256(data).hexdigest() != SOURCE_SHA:
        raise ValueError("unexpected J2J aggregate report bytes")
    return json.loads(data)


def decode(report):
    if (report["schema"] != "institutional-lab/j2j-oregon-washington/v1"
            or report["release"] != "R2026Q3" or report["year"] != 2024):
        raise ValueError("incorrect J2J release metadata")
    cells, seen = {}, set()
    for row in report["quarters"]:
        q, d, o = row["quarter"], row["destination_fips"], row["origin_fips"]
        key = q, d, o
        if (type(q) is not int or q not in QUARTERS or d not in DESTINATIONS
                or o not in (*DESTINATIONS, "00") or key in seen):
            raise ValueError("unexpected or duplicate J2J panel row")
        seen.add(key)
        if o == "00":
            continue  # Published all-origin row overlaps the selected routes.
        scope = "same_state" if o == d else "partner_state"
        for label, (count, stable) in FIELDS.items():
            n, y = row[count], row[stable]
            if type(n) is not int or type(y) is not int or not 0 <= y <= n or n == 0:
                raise ValueError("nonpositive denominator or invalid stable subset")
            cells[q, d, scope, label] = n, y
    if set(cells) != set(product(QUARTERS, DESTINATIONS, SCOPES, CLASSES)):
        raise ValueError("incomplete J2J panel")
    return cells


def pool(cells, quarters, destination, scopes, categories):
    rows = [cells[q, destination, s, c] for q, s, c in product(quarters, scopes, categories)]
    return tuple(map(sum, zip(*rows, strict=True)))


def rate(point):
    n, yes = point
    return F(yes, n)


def brier_total(point, forecast):
    n, yes = point
    return yes*(1-forecast)**2 + (n-yes)*forecast**2


def route_standardization(cells, d):
    counts = {s: [pool(cells, QUARTERS, d, (s,), (c,)) for c in CLASSES] for s in SCOPES}
    same, partner = (counts[s] for s in SCOPES)
    same_raw, partner_raw = [F(sum(y for n, y in t), sum(n for n, y in t))
                             for t in (same, partner)]
    partner_at_same_mix = sum(F(n, sum(x for x, _ in same))*rate(p)
                              for (n, _), p in zip(same, partner, strict=True))
    return dict(
        annual_mix_counts={s: {c: dict(switch_events=n, stable_events=y)
                               for c, (n, y) in zip(CLASSES, counts[s], strict=True)} for s in SCOPES},
        same_state=same_raw, partner_state=partner_raw, partner_at_same_state_class_mix=partner_at_same_mix,
        partner_minus_same=partner_raw-same_raw,
        within_class_component_at_same_mix=partner_at_same_mix-same_raw,
        composition_component_at_partner_rates=partner_raw-partner_at_same_mix,
    )


def build(report):
    cells = decode(report)
    models = ("destination", "destination_class", "destination_class_scope")
    benchmarks = {}
    for d in DESTINATIONS:
        base = rate(pool(cells, TRAIN, d, SCOPES, CLASSES))
        forecasts = {}
        for s, c in product(SCOPES, CLASSES):
            forecasts[s, c] = (base, rate(pool(cells, TRAIN, d, SCOPES, (c,))),
                               rate(pool(cells, TRAIN, d, (s,), (c,))))
        scored = {}
        for quarters, label in [((3,), "Q3"), ((4,), "Q4"), (HOLDOUT, "Q3-Q4")]:
            scored[label] = {}
            for s in SCOPES:
                n = sum(cells[q, d, s, c][0] for q, c in product(quarters, CLASSES))
                scores = [
                    sum(brier_total(cells[q, d, s, c], forecasts[s, c][i])
                        for q, c in product(quarters, CLASSES))/n
                    for i in range(len(models))
                ]
                scored[label][s] = dict(switch_events=n, brier=dict(zip(models, scores, strict=True)),
                                        destination_minus_class=scores[0]-scores[1],
                                        class_minus_class_scope=scores[1]-scores[2])
        benchmarks[STATES[d]] = dict(
            annual_standardization=route_standardization(cells, d),
            forecast={s: {c: dict(zip(models, forecasts[s, c], strict=True)) for c in CLASSES} for s in SCOPES},
            holdout=scored,
        )
    return dict(
        schema="institutional-lab/j2j-stable-transfer/v1", source_aggregate_sha256=SOURCE_SHA,
        source_release=report["release"], year=report["year"], fit_quarters=TRAIN, score_quarters=HOLDOUT,
        scope="Four-quarter observed job-switch-event panel; not person-linked, residential or causal.",
        by_destination=benchmarks,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source", type=Path, default=SOURCE)
    args = p.parse_args()
    print(json.dumps(build(read_source(args.source)), default=str, sort_keys=True, indent=2))
