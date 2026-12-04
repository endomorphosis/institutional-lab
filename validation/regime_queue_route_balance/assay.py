"""Recover signed route changes from two frozen queue-factorial receipts only."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PANELS = {
    "freeze": (48, "a5e986d218f24b919564b312d557e182ab3fbeab259a05b7ffb6dfc5744a9c48"),
    "replication": (96, "a8e3f46a15f0c7358a9a797a787ce167d1c96fbb0cd721f72cb0b283ae282f09"),
}
REGIMES = ("hereditary", "neo_monarchy", "resident_vote")
ROUTES = tuple(permutations(REGIMES, 2))
ENVIRONMENTS = ("abundant", "constrained")
PAIRS = {
    "order_live": ("live_baseline", "live_reverse"),
    "order_opening": ("opening_baseline", "opening_reverse"),
    "freeze_baseline": ("live_baseline", "opening_baseline"),
    "freeze_reverse": ("live_reverse", "opening_reverse"),
}
ARMS = {arm for pair in PAIRS.values() for arm in pair}
ROUTE_EVENTS = ("crossing_gain", "crossing_loss", "destination_switch_in", "destination_switch_out")
ORDER_PAIRS = ("order_live", "order_opening")
LABELS = ("baseline_only", "reverse_only", "destination_switched", "both", "neither")


def _route_rates(values):
    return {f"{a}->{b}": values[a, b] for a, b in ROUTES}


def _event_tallies():
    return {name: Counter() for name in ROUTE_EVENTS}


def _signed(events):
    return Counter({
        r: events["crossing_gain"][r] - events["crossing_loss"][r]
        + events["destination_switch_in"][r] - events["destination_switch_out"][r]
        for r in ROUTES
    })


def _difference(left, right):
    return Counter({r: left[r] - right[r] for r in ROUTES})


def _absolute(values):
    return sum(abs(values[r]) for r in ROUTES)


def _routes_and_balances(values):
    arrivals = {d: sum(values[o, d] for o in REGIMES if o != d) for d in REGIMES}
    departures = {o: sum(values[o, d] for d in REGIMES if o != d) for o in REGIMES}
    occupancy = {r: arrivals[r] - departures[r] for r in REGIMES}
    net = sum(values.values())
    if sum(arrivals.values()) != net or sum(departures.values()) != net or sum(occupancy.values()) != 0:
        raise ArithmeticError("route and occupancy deltas do not reconcile")
    return {
        "signed_route_deltas": _route_rates(values),
        "crossing_count_delta": net,
        "arrival_delta_by_regime": arrivals,
        "departure_delta_by_regime": departures,
        "queue_attributed_occupancy_delta_by_regime": occupancy,
        "absolute_signed_route_delta_sum": _absolute(values),
    }


def _identity_counts(events):
    n = {k: sum(v.values()) for k, v in events.items()}
    if n["destination_switch_in"] != n["destination_switch_out"]:
        raise ArithmeticError("switch inflow and outflow counts differ")
    return dict(gains=n["crossing_gain"], losses=n["crossing_loss"], switches=n["destination_switch_in"])


def _source_counts(counts, seen):
    """Only varying rows can be counted exactly; common rows reconcile as constraints."""
    if any(type(counts[key]) is not int or counts[key] < 0 for key in LABELS):
        raise ValueError("invalid archived pair partition")
    if any(seen[key] != counts[key] for key in LABELS[:3]) or any(
            seen[key] > counts[key] for key in LABELS[3:]) or counts["destination_switched"] > counts["both"]:
        raise ValueError("differing founder routes disagree with archived paired counts")
    return sum(counts[k] for k in LABELS if k != "destination_switched")


def _cell(cell, *, origins_present):
    placement = cell["placement"]
    if type(placement) is not list or sorted(placement) != list(REGIMES):
        raise ValueError("invalid placement in queue receipt")
    known = {k: {r: Counter() for r in REGIMES} for k in PAIRS}
    events = {k: _event_tallies() for k in PAIRS}
    ids = set()
    identity_overlap = Counter(dict(disappears=0, emerges=0, persists=0))
    for row in cell["differing_founders"]:
        founder, site, dest = row["founder"], row["origin"], row["destinations"]
        if (type(founder) is not int or founder < 0 or founder in ids
                or type(site) is not int or not 0 <= site < 3 or set(dest) != ARMS
                or any(d is not None and (type(d) is not int or not 0 <= d < 3 or d == site)
                       for d in dest.values())
                or len(set(dest.values())) < 2):
            raise ValueError("invalid or repeated differing founder route")
        ids.add(founder)
        origin = placement[site]
        live = dest["live_baseline"] != dest["live_reverse"]
        opening = dest["opening_baseline"] != dest["opening_reverse"]
        if live or opening:
            identity_overlap["persists" if live and opening else "disappears" if live else "emerges"] += 1
        for name, (before, after) in PAIRS.items():
            start, end = dest[before], dest[after]
            p = known[name][origin]
            if start is None and end is None:
                p["neither"] += 1
            elif start is None:
                p["reverse_only"] += 1
                events[name]["crossing_gain"][origin, placement[end]] += 1
            elif end is None:
                p["baseline_only"] += 1
                events[name]["crossing_loss"][origin, placement[start]] += 1
            else:
                p["both"] += 1
                if start != end:
                    p["destination_switched"] += 1
                    events[name]["destination_switch_out"][origin, placement[start]] += 1
                    events[name]["destination_switch_in"][origin, placement[end]] += 1
    exposures = set()
    if cell["outcomes"].keys() != PAIRS.keys():
        raise ValueError("expected all four archived contrast partitions")
    for name, archived in cell["outcomes"].items():
        known_all = Counter()
        for c in known[name].values():
            known_all.update(c)
        exposed = _source_counts(archived, known_all)
        exposures.add(exposed)
        if origins_present:
            splits = {r: cell["origins"][r][name] for r in REGIMES}
            if sum(_source_counts(p, known[name][r]) for r, p in splits.items()) != exposed or any(
                    sum(splits[r][key] for r in REGIMES) != archived[key] for key in LABELS):
                raise ValueError("case origin partitions disagree with archive")
        if sum(_signed(events[name]).values()) != archived["reverse_only"] - archived["baseline_only"]:
            raise ValueError("case route totals disagree with archived crossing count change")
    if len(exposures) != 1 or cell.get("exposure", next(iter(exposures))) != next(iter(exposures)):
        raise ValueError("case eligibility differs across arms")
    return events, identity_overlap, next(iter(exposures))


def _compare_against_aggregate(events, archived, *, origin=None):
    for name, source in archived["contrasts"].items():
        if origin is None:
            summary = _identity_counts(events[name])
        else:
            summary = _identity_counts({k: Counter({r: v for r, v in c.items() if r[0] == origin})
                                        for k, c in events[name].items()})
        if (summary != dict(gains=source["reverse_only"], losses=source["baseline_only"],
                            switches=source["destination_switched"])
                or source["net"] != summary["gains"] - summary["losses"]):
            raise ValueError("pooled paired counts differ from archive")


def _interaction(vectors):
    a = _difference(vectors["order_opening"], vectors["order_live"])
    if a != _difference(vectors["freeze_reverse"], vectors["freeze_baseline"]):
        raise ValueError("route interaction does not reconcile across both rectangle orientations")
    return a


def _check_panel(raw, name, expected_cells):
    cells = raw["cells"]
    if (raw["schema"] != f"institutional-lab/regime-queue-executive-{name}/v1" or raw["queue"] != 3
            or raw["worlds"] != expected_cells or len(cells) != expected_cells
            or any(type(c["seed"]) is not int or c["seed"] < 0 for c in cells)):
        raise ValueError("unexpected archive panel schema")
    seeds = {c["seed"] for c in cells}
    expected = set(product(ENVIRONMENTS, seeds, permutations(REGIMES)))
    seen = {(c["environment"], c["seed"], tuple(c["placement"])) for c in cells}
    if len(seen) != len(cells) or seen != expected:
        raise ValueError("incomplete or repeated archived environment/seed/placement")


def analyze(raw, name, expected_cells):
    _check_panel(raw, name, expected_cells)
    cells = raw["cells"]
    origins_present = name == "freeze"
    pooled = {k: _event_tallies() for k in PAIRS}
    churn = Counter()
    nonzero = Counter()
    interaction_total, overlap_total = Counter(), Counter()
    nonzero_receipts = []
    exposure = 0
    for cell in cells:
        events, overlap, eligible = _cell(cell, origins_present=origins_present)
        exposure += eligible
        overlap_total.update(overlap)
        for key, tally in events.items():
            for effect, routes in tally.items():
                pooled[key][effect].update(routes)
        vectors = {k: _signed(tally) for k, tally in events.items()}
        interaction = _interaction(vectors)
        interaction_total.update(interaction)
        shown = {k: vectors[k] for k in ORDER_PAIRS} | {"order_by_score_interaction": interaction}
        for key, vector in shown.items():
            churn[key] += _absolute(vector)
            nonzero[key] += any(vector.values())
        if cell["differing_founders"]:
            nonzero_receipts.append({
                **{key: cell[key] for key in ("environment", "seed", "placement")},
                "eligible_founder_count": eligible,
                "order_effects": {k: {**_routes_and_balances(vectors[k]), **_identity_counts(events[k])}
                                  for k in ORDER_PAIRS},
                "order_by_score_interaction": _routes_and_balances(interaction),
            })

    if dict(overlap_total) != raw["order_sensitive_identities"] or raw.get("exposure", exposure) != exposure:
        raise ValueError("pooled identity overlap or eligibility totals differ from archive")
    _compare_against_aggregate(pooled, raw["total"])
    for origin in REGIMES:
        _compare_against_aggregate(pooled, raw["by_origin_regime"][origin], origin=origin)
    vectors = {k: _signed(tally) for k, tally in pooled.items()}
    interaction = _interaction(vectors)
    if interaction != interaction_total or sum(interaction.values()) != raw["total"]["crossing_count_interaction"]:
        raise ValueError("pooled order-by-score interaction differs from archive")
    output = {}
    for key in ORDER_PAIRS:
        tally = pooled[key]
        counts = _identity_counts(tally)
        raw_l1 = counts["gains"] + counts["losses"] + 2 * counts["switches"]
        row = _routes_and_balances(vectors[key])
        if not row["absolute_signed_route_delta_sum"] <= churn[key] <= raw_l1:
            raise ArithmeticError("route churn violates triangle inequality")
        output[key] = {
            **row, **counts,
            "route_events_before_netting": {k: _route_rates(v) for k, v in tally.items()},
            "route_event_l1_before_cell_netting": raw_l1,
            "sum_cell_absolute_signed_route_deltas_before_pooling": churn[key],
            "cells_with_nonzero_signed_route_vector": nonzero[key],
        }
    key = "order_by_score_interaction"
    return {
        "cells": len(cells), "eligible_founder_case_occurrences": exposure, "order_effects": output,
        key: {
            **_routes_and_balances(interaction),
            "sum_cell_absolute_signed_route_deltas_before_pooling": churn[key],
            "cells_with_nonzero_signed_route_vector": nonzero[key],
        },
        "cells_with_any_recorded_differing_founder": nonzero_receipts,
    }


def replay(root=ROOT):
    panels = {}
    for name, (n, pin) in PANELS.items():
        path = Path("validation") / f"regime_queue_executive_{name}" / "report.json"
        data = (root / path).read_bytes()
        if sha256(data).hexdigest() != pin:
            raise ValueError(f"{name} queue archive SHA256 mismatch")
        panels[name] = {
            "source": {"path": str(path), "sha256": pin, "bytes": len(data)},
            **analyze(json.loads(data), name, n),
        }
    return {
        "schema": "institutional-lab/regime-queue-route-balance/v1",
        "queue_tick": 3,
        "scope": [
            "Read only two frozen synthetic queue-factorial difference receipts, no world imports or reruns. "
            "Freeze and replication panels are never pooled.",
            "Reverse order minus baseline separately with live and opening executive scoring. The interaction "
            "is opening-score order effect minus live-score order effect. A switch contributes one negative "
            "old route and one positive new route, with no change in crossing count.",
            "Each directed route maps origin and destination sites to the cell's assigned regimes. Arrival "
            "and departure deltas cover only eligible founders; queue-attributed occupancy is their "
            "difference, not an independently measured resident stock, long-run occupancy or absolute flow.",
            "Raw route-event L1 counts gains and losses once and switches twice. Cell L1 sums absolute "
            "signed route deltas within each cell and only then pools. Pooled L1 takes absolute values "
            "after pooling signed route deltas. These distinct measures expose cancellation.",
            "Unchanged routes are absent from difference receipts. Neither absolute route volumes nor "
            "case-independent probabilities are identified. Summary comparisons are finite synthetic "
            "queue diagnostics, not empirical mobility, welfare, equilibrium or causal regime rankings.",
        ],
        "panels": panels,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new path (never overwritten)")
    args = parser.parse_args()
    output = json.dumps(replay(), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(output, end="")
    else:
        with args.output.open("x", encoding="utf-8") as file:
            file.write(output)


if __name__ == "__main__":
    main()
