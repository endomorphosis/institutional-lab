"""Exhaustive regime placements crossed with a system-wide household exit toggle."""

import argparse
from collections import Counter
from dataclasses import asdict
from fractions import Fraction
from itertools import permutations, product
import json
from pathlib import Path

from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _digest, _rng_states

DESIGN = Path(__file__).with_name("design.json")
NEO, VOTE, HEREDITARY = REGIMES
PLACEMENTS = tuple(permutations(REGIMES))
METRICS = ("founder_meals", "founder_survivors", "resident_population")


def opening_digest(world):
    """Compare declared physical, personal, fiscal, political and RNG openings."""
    config = asdict(world.config)
    del config["exit_enabled"]
    sites = [{k: v for k, v in s.items() if k not in ("regime", "initial_regime")}
             for s in world.societies]
    return _digest(dict(config=config, sites=sites, groups=world.groups,
                        people=[asdict(p) for p in world.people.values()],
                        resources=[s.report() for s in world.resource_states],
                        claims=world.claim_report(), office=world.executives,
                        politics=world.political_states, rng=_rng_states(world),
                        trait_hashes=[world.initial_trait_hash, world.initial_social_trait_hash,
                                      world.initial_reproductive_trait_hash]))


def run_cell(config, seed, placement, *, world_type=IntegratedSocietyWorld, on_tick=None):
    """Run an untouched cell; optional observers must not modify state."""
    world = world_type(seed=seed, config=config, regimes=placement)
    digest = opening_digest(world)
    founders = {p.pid: p.group for p in world.living()}
    meals = Counter()
    trace = []
    for tick in range(1, config.horizon + 1):
        opening = {p.pid for p in world.living()}
        obs_at = len(world.observations)
        events_at = len(world.mechanism_events)
        before_cost = world.outflows["migration"]
        world.step()
        world.check()
        rows = world.observations[obs_at:]
        if (len(rows) != len(opening) or {r["pid"] for r in rows} != opening
                or any(r["tick"] != tick or r["scope"] != "final_after_migration" or
                       type(r["consumption"]) is not int or not 0 <= r["consumption"] <= 2
                       for r in rows)):
            raise ArithmeticError("Invalid observations for opening roster")
        if tuple(s["regime"] for s in world.societies) != placement:
            raise ArithmeticError("Fixed regime assignment changed")
        moves = [dict(origin=e["origin"], destination=e["destination"],
                      people=list(e["household"]), cost=e["food_cost"])
                 for e in world.mechanism_events[events_at:] if e["event"] == "migration_committed"]
        if (sum(m["cost"] for m in moves) != world.outflows["migration"] - before_cost
                or (moves and not config.exit_enabled)):
            raise ArithmeticError("Invalid migration accounting")
        if on_tick is not None:
            on_tick(world, rows)
        for r in rows:
            if r["pid"] in founders:
                meals[r["pid"]] += r["consumption"]
        trace.append(dict(tick=tick, meals=sorted([r["pid"], r["consumption"]]
                                                 for r in rows if r["pid"] in founders),
                          living=sorted([p.pid, p.group] for p in world.living()), moves=moves))
    living = dict(trace[-1]["living"])
    sites = [dict(site=i, initial_regime=placement[i],
                  founders=sum(origin == i for origin in founders.values()),
                  founder_meals=sum(meals[p] for p in founders if founders[p] == i),
                  founder_survivors=sum(p in living for p in founders if founders[p] == i),
                  resident_population=sum(site == i for site in living.values()),
                  funded_policy_selections=dict(world.societies[i]["policy_counts"]))
             for i in range(3)]
    return dict(placement=list(placement), exit_enabled=config.exit_enabled,
                opening_sha256=digest, closing_rng_sha256=_digest(_rng_states(world)),
                founders=sorted([p, i] for p, i in founders.items()),
                movement=dict(households=sum(len(t["moves"]) for t in trace),
                              crossings=sum(len(m["people"]) for t in trace for m in t["moves"]),
                              cost=world.outflows["migration"]),
                trace_sha256=_digest(trace),
                sites=sites, trace=trace)


def swap_contrasts(cells):
    """Change both focal and other-site assignments, preserving the hereditary site."""
    index = {(tuple(c["placement"]), c["exit_enabled"]): c for c in cells}
    if len(cells) != 12 or set(index) != set(product(PLACEMENTS, (False, True))):
        raise ValueError("Require every placement/exit cell exactly once")
    rows = []
    for site, hereditary_site in permutations(range(3), 2):
        other = 3 - site - hereditary_site
        neo_at_site = [None] * 3
        neo_at_site[site], neo_at_site[other], neo_at_site[hereditary_site] = NEO, VOTE, HEREDITARY
        vote_at_site = list(neo_at_site)
        vote_at_site[site], vote_at_site[other] = VOTE, NEO

        def gap(gate, metric):
            return (index[tuple(neo_at_site), gate]["sites"][site][metric]
                    - index[tuple(vote_at_site), gate]["sites"][site][metric])

        rows.append(dict(site=site, hereditary_site=hereditary_site, other_site=other,
                         gaps={m: dict(exit_off=gap(False, m), exit_on=gap(True, m),
                                       interaction=gap(True, m) - gap(False, m)) for m in METRICS}))
    return rows


def report(*, with_trace=False):
    design = json.loads(DESIGN.read_text())
    blocks = []
    for environment, seed in product(design["environments"], design["seeds"]):
        cells = [run_cell(IntegratedConfig(**design["settings"], environment=environment,
                                         horizon=design["ticks"], exit_enabled=gate),
                          seed, placement)
                 for placement, gate in product(PLACEMENTS, (False, True))]
        if len({c["opening_sha256"] for c in cells}) != 1:
            raise ArithmeticError("Treatments do not share the declared opening state")
        if not with_trace:
            for cell in cells:
                del cell["trace"]
        blocks.append(dict(environment=environment, seed=seed, cells=cells,
                           contrasts=swap_contrasts(cells)))
    summaries = {}
    for label in [*design["environments"], "pooled"]:
        rows = [r for b in blocks if label in (b["environment"], "pooled") for r in b["contrasts"]]
        summaries[label] = {
            m: {k: summarize([r["gaps"][m][k] for r in rows])
                for k in ("exit_off", "exit_on", "interaction")} for m in METRICS}
    return dict(schema="institutional-lab/regime-placement-exit-report/v1", design=design,
                empirical_evidence=False, blocks=blocks, summary=summaries)


def summarize(x):
    return dict(n=len(x), negative=sum(v < 0 for v in x), ties=sum(v == 0 for v in x),
                positive=sum(v > 0 for v in x), minimum=min(x), maximum=max(x),
                exact_mean=str(Fraction(sum(x), len(x))))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--with-trace", action="store_true")
    args = parser.parse_args()
    print(json.dumps(report(with_trace=args.with_trace), sort_keys=True, separators=(",", ":")))
