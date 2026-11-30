"""Score IRS persistence forecasts against full published domestic margins."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

from empirical.irs_route_income_holdout.assay import sign
from empirical.irs_state_income_mix import assay as source

MEASURES = {"returns": (0, 1), "agi_thousands": (2, 3)}


def endpoint_totals(routes, keys, index):
    inbound, outbound = dict.fromkeys(keys, 0), dict.fromkeys(keys, 0)
    for (o, d), row in routes.items():
        outbound[o] += row[index]
        inbound[d] += row[index]
    return {s: (inbound[s], outbound[s]) for s in keys}


def read_wave(folder, year):
    views = {}
    for side, expected in source.SHA[year].items():
        raw = (folder / f"state{side}flow{year}.csv").read_bytes()
        if sha256(raw).hexdigest() != expected:
            raise ValueError(f"source digest mismatch: {year} {side}")
        views[side] = source.read_table(raw, side)
    (inbound, routes), (outbound, second_routes) = views["in"], views["out"]
    if routes != second_routes or any(inbound[s][0] != outbound[s][0] for s in inbound):
        raise ValueError("inbound and outbound copies disagree")
    return routes, inbound, outbound


def net(pair):
    return pair[0]-pair[1]


def score(forecast, target):
    total = len(target)
    return dict(
        inbound_mae=F(sum(abs(forecast[s][0]-target[s][0]) for s in target), total),
        outbound_mae=F(sum(abs(forecast[s][1]-target[s][1]) for s in target), total),
        net_mae=F(sum(abs(net(forecast[s])-net(target[s])) for s in target), total),
        net_sign_matches=sum(sign(net(forecast[s])) == sign(net(target[s])) for s in target),
    )


def study(train, holdout):
    tr, ti, to = train
    hr, hi, ho = holdout
    keys = sorted(ti)
    if not keys or any(set(v) != set(keys) for v in (to, hi, ho)):
        raise ValueError("incompatible endpoint rosters")
    if any(n <= 0 or a == -1 for routes in (tr, hr) for n, _, a in routes.values()):
        raise ValueError("nonpositive route count or suppressed named AGI")
    common = tr.keys() & hr.keys()
    if not common:
        raise ValueError("no matched named routes for retrospective bridge")
    both = {}
    for name, (route_idx, margin_idx) in MEASURES.items():
        # Predictions use only the training values and the known endpoint universe.
        named = endpoint_totals(tr, keys, route_idx)
        full = {s: (ti[s][margin_idx], to[s][margin_idx]) for s in keys}
        actual = {s: (hi[s][margin_idx], ho[s][margin_idx]) for s in keys}
        actual_named = endpoint_totals(hr, keys, route_idx)
        prior_matched = endpoint_totals({r: tr[r] for r in common}, keys, route_idx)
        actual_matched = endpoint_totals({r: hr[r] for r in common}, keys, route_idx)
        endpoints = {}
        bridge_l1 = 0
        net_full_l1 = 0
        net_common_l1 = 0
        for s in keys:
            # Work in both directions; signed net is the same linear accounting.
            coverage_prior = tuple(f-n for f, n in zip(full[s], named[s]))
            coverage_actual = tuple(f-n for f, n in zip(actual[s], actual_named[s]))
            # Unlisted AGI can be signed. No sign assumption about the residual.
            if name == "returns" and min(*coverage_prior, *coverage_actual) < 0:
                raise ValueError("published count margin below named routes")
            e = tuple(h-f for h, f in zip(actual[s], full[s]))
            matched = tuple(h-f for h, f in zip(actual_matched[s], prior_matched[s]))
            turnover = tuple((h-hc)-(f-fc) for h, hc, f, fc in zip(
                actual_named[s], actual_matched[s], named[s], prior_matched[s]))
            coverage_drift = tuple(h-f for h, f in zip(coverage_actual, coverage_prior))
            bridge = tuple(t+c for t, c in zip(turnover, coverage_drift))
            if tuple(a+b for a, b in zip(matched, bridge)) != e:
                raise ArithmeticError("full-minus-training error does not reconcile")
            bridge_l1 += abs(net(bridge))
            net_full_l1 += abs(net(e))
            net_common_l1 += abs(net(matched))
            endpoints[s] = dict(forecast_named=named[s], forecast_full=full[s],
                                observed_full=actual[s], observed_named=actual_named[s],
                                train_unallocated=coverage_prior, holdout_unallocated=coverage_actual,
                                common_route_change=matched, named_support_change=turnover,
                                unallocated_change=coverage_drift)
        if abs(net_full_l1-net_common_l1) > bridge_l1:
            raise ArithmeticError("net L1 difference exceeds bridge L1")
        both[name] = dict(
            named_forecast=score(named, actual), full_forecast=score(full, actual),
            retrospective_common_forecast=score(prior_matched, actual_matched),
            full_minus_common_net_l1=net_full_l1-net_common_l1,
            bridge_net_l1=bridge_l1,
            endpoints=endpoints,
        )
    return dict(states=len(keys), training_named_routes=len(tr), holdout_named_routes=len(hr),
                common_named_routes=len(common), measures=both)


def report(folder):
    return dict(
        schema="institutional-lab/irs-endpoint-holdout/v1",
        sources={source.ROOT+f"state{d}flow{y}.csv": s for y, ds in source.SHA.items() for d, s in ds.items()},
        design="Freeze 2022–23 endpoint predictions, score 2023–24 published full domestic margins; "
               "common-support comparator and support bridge are retrospective only.",
        endpoint_pair_order=["inflow", "outflow"],
        **study(read_wave(folder, "2223"), read_wave(folder, "2324")),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_folder", type=Path)
    args = p.parse_args()
    print(json.dumps(report(args.source_folder), sort_keys=True, indent=2, default=str))
