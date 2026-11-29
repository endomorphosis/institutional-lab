"""Backtest of joint route count and AGI persistence on matched IRS routes."""
import argparse
from fractions import Fraction as F
import json
from pathlib import Path

from empirical.irs_route_income_holdout import assay as prior
from empirical.irs_state_income_mix import assay as sources


def loss_attribution_twice(loss):
    """Allocate reduction in loss by averaging both substitution orders."""
    a, b, c, d = (loss[k] for k in ("frozen", "observed_count", "observed_rate", "observed_both"))
    return (a-b)+(c-d), (a-c)+(b-d)


def forecasts(train):
    """Freeze predictions on all training routes before inspecting holdout."""
    rates = prior.fit(train)
    return {route: (row[0], rates["directed_route", route]) for route, row in train.items()}, rates["pooled", None]


def study(train, holdout):
    frozen, pooled = forecasts(train)
    routes = sorted(frozen.keys() & holdout.keys())
    if not routes:
        raise ValueError("no shared published support")
    if any(holdout[k][0] <= 0 or holdout[k][2] == -1 for k in routes):
        raise ValueError("nonpositive count or suppressed income")
    n0 = {k: frozen[k][0] for k in routes}
    n1 = {k: holdout[k][0] for k in routes}
    observed = {k: holdout[k][2]*prior.CENTS_PER_THOUSAND for k in routes}
    r0 = {k: frozen[k][1] for k in routes}
    r1 = {k: F(observed[k], n1[k]) for k in routes}
    ledger = {
        "frozen": {k: n0[k]*r0[k] for k in routes},
        "frozen_pooled": {k: n0[k]*pooled for k in routes},
        "observed_count": {k: n1[k]*r0[k] for k in routes},
        "observed_rate": {k: n0[k]*r1[k] for k in routes},
        "observed_both": observed,
    }
    net = prior.balance(observed)
    total_returns = sum(n1.values())
    cells = {}
    for cell, edges in ledger.items():
        nets = prior.balance(edges)
        route_l1 = sum(abs(edges[k]-observed[k]) for k in routes)
        state_l1 = sum(abs(nets[s]-net[s]) for s in net)
        if state_l1 > 2*route_l1:
            raise ArithmeticError("state divergence exceeds gross route error bound")
        cells[cell] = dict(
            route_l1_cents=F(route_l1),
            route_l1_cents_per_holdout_return=F(route_l1)/total_returns,
            state_net_l1_cents=F(state_l1),
            state_net_mae_cents=F(state_l1)/len(net),
            state_net_sign_matches=sum(prior.sign(nets[s]) == prior.sign(net[s]) for s in net),
            state_net_cents=dict(nets),
        )
    attribution = {}
    for metric in ("route_l1_cents", "state_net_l1_cents"):
        count_twice, rate_twice = loss_attribution_twice({k: v[metric] for k, v in cells.items()})
        if count_twice+rate_twice != 2*(cells["frozen"][metric]-cells["observed_both"][metric]):
            raise ArithmeticError("loss allocation fails to reconcile")
        attribution[metric] = dict(count=count_twice/2, rate=rate_twice/2)

    n0_net, n1_net = prior.balance(n0), prior.balance(n1)
    return dict(
        train_named_routes=len(train), holdout_named_routes=len(holdout), common_named_routes=len(routes),
        train_common_returns=sum(n0.values()), holdout_common_returns=total_returns,
        holdout_named_returns=sum(row[0] for row in holdout.values()),
        states=len(net),
        frozen_count_route_l1_returns=sum(abs(n0[k]-n1[k]) for k in routes),
        frozen_count_state_net_mae_returns=F(sum(abs(n0_net[s]-n1_net[s]) for s in net), len(net)),
        frozen_count_state_net_sign_matches=sum(prior.sign(n0_net[s]) == prior.sign(n1_net[s]) for s in net),
        cells=cells, symmetric_loss_reduction_cents=attribution,
    )


def report(folder):
    train, _ = prior.native_views(folder, "2223")
    holdout, _ = prior.native_views(folder, "2324")
    return dict(
        schema="institutional-lab/irs-route-joint-holdout/v1",
        sources={sources.ROOT+f"state{d}flow{y}.csv": s
                 for y, ds in sources.SHA.items() for d, s in ds.items()},
        design="One-year matched published support; frozen cells use prior-year counts and rates only; "
               "observed substitutions are retrospective diagnostics, not forecasts.",
        **study(train, holdout),
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source_folder", type=Path)
    args = p.parse_args()
    print(json.dumps(report(args.source_folder), sort_keys=True, indent=2, default=str))


if __name__ == "__main__":
    main()
