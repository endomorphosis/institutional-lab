"""Frozen AGI intensity benchmarks, conditional on observed holdout return counts."""
import argparse
from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

from empirical.irs_state_income_mix import assay as prior

CENTS_PER_THOUSAND = 100_000
MODELS = ("pooled", "origin", "destination", "directed_route")


def native_views(folder, year):
    views = {}
    for direction, digest in prior.SHA[year].items():
        raw = (folder / f"state{direction}flow{year}.csv").read_bytes()
        if sha256(raw).hexdigest() != digest:
            raise ValueError(f"wrong source bytes: {year} {direction}")
        views[direction] = prior.read_table(raw, direction)
    if views["in"][1] != views["out"][1]:
        raise ValueError("named route copies disagree")
    return views["out"][1], views["out"][0]


def fit(train):
    buckets = defaultdict(lambda: [0, 0])
    for (o, d), (n, _, agi) in train.items():
        if n <= 0 or agi == -1:
            raise ValueError("nonpositive count or suppressed income")
        for label in (("pooled", None), ("origin", o), ("destination", d), ("directed_route", (o, d))):
            buckets[label][0] += n
            buckets[label][1] += agi
    return {key:round(F(a*CENTS_PER_THOUSAND, n)) for key, (n, a) in buckets.items()}


def balance(edges):
    net = defaultdict(int)
    for (o, d), flow in edges.items():
        net[o] -= flow
        net[d] += flow
    if sum(net.values()) != 0:
        raise ArithmeticError("double-entry ledger mismatch")
    return net


def sign(x):
    return (x > 0) - (x < 0)


def study(train, test):
    weights = fit(train)  # Never subset fitting using holdout support.
    common = sorted(train.keys() & test.keys())
    if not common:
        raise ValueError("no shared published support")
    if any(test[k][0] <= 0 or test[k][2] == -1 for k in common):
        raise ValueError("nonpositive count or suppressed income")
    target = {k: test[k][2]*CENTS_PER_THOUSAND for k in common}
    counts = {k: test[k][0] for k in common}
    net_actual, net_count = balance(target), balance(counts)
    n_total = sum(counts.values())
    keys = list(sorted(net_actual))
    results = {}
    for name in MODELS:
        buckets = {"pooled": lambda k: None, "origin": lambda k: k[0],
                   "destination": lambda k: k[1], "directed_route": lambda k: k}
        pred = {k: counts[k]*weights[name, buckets[name](k)] for k in common}
        net_pred = balance(pred)
        route_l1 = sum(abs(target[k]-pred[k]) for k in common)
        net_l1 = sum(abs(net_actual[k]-net_pred[k]) for k in keys)
        if net_l1 > 2*route_l1:
            raise ArithmeticError("net divergence violates route-error bound")
        results[name] = dict(route_l1_cents=route_l1,
                             route_weighted_mae_cents_per_return=F(route_l1, n_total),
                             state_net_mae_cents=F(net_l1, len(keys)),
                             state_net_sign_matches=sum(sign(net_actual[k]) == sign(net_pred[k]) for k in keys),
                             state_net_cents=dict(net_pred))
    return dict(common_named_routes=len(common), train_named_routes=len(train), holdout_named_routes=len(test),
                holdout_common_returns=n_total, holdout_named_returns=sum(v[0] for v in test.values()),
                states=len(keys), observed_state_net_cents=dict(net_actual),
                observed_state_net_returns=dict(net_count),
                both_signs_known_and_opposed=[k for k in keys if net_actual[k]*net_count[k] < 0],
                pooled_training_cents_per_return=weights["pooled", None], models=results)


def report(folder):
    train, _ = native_views(folder, "2223")
    test, margins = native_views(folder, "2324")
    return dict(schema="institutional-lab/irs-route-income-holdout/v1",
                sources={prior.ROOT+f"state{d}flow{y}.csv":s for y,ds in prior.SHA.items() for d,s in ds.items()},
                design="2022-23 calibration, 2023-24 scores conditional on observed return counts; no inflation adjustment or tuning",
                holdout_published_domestic_returns=sum(row[1] for row in margins.values()),
                **study(train, test))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_folder", type=Path)
    args = p.parse_args()
    print(json.dumps(report(args.source_folder), sort_keys=True, indent=2, default=str))
