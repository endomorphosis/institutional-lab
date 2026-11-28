"""Score unchanged destination baselines on eight disjoint simulation seeds."""
from __future__ import annotations

from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from institutional_lab.integrated_society import IntegratedConfig
from validation.regime_destination_transfer import assay as baseline
from validation.regime_migration_endpoints import assay as endpoints
from validation.regime_placement_exit import assay as placement

HERE = Path(__file__).resolve().parent
FRESH_SEEDS = tuple(range(884, 892))
DESIGN_SHA256 = "34738fde4bdfeeb44d612392bca382600ce538edd51966411c25ca77ad988a5c"


def get_design():
    raw = placement.DESIGN.read_bytes()
    if sha256(raw).hexdigest() != DESIGN_SHA256:
        raise ValueError("opening simulation design differs from the pinned development panel")
    data = json.loads(raw)
    if (tuple(data["seeds"]) != baseline.SEEDS
            or tuple(data["environments"]) != baseline.ENVIRONMENTS
            or data["ticks"] != 8 or set(FRESH_SEEDS) & set(baseline.SEEDS)
            or tuple(placement.PLACEMENTS) != baseline.PLACEMENTS):
        raise ValueError("development and fresh panel definitions disagree")
    return data


def fit_development():
    """Pin development bytes and train once in each environment, without target input."""
    raw = baseline.SOURCE.read_bytes()
    if sha256(raw).hexdigest() != baseline.SOURCE_SHA256:
        raise ValueError("development endpoint report differs from the pinned artifact")
    data = json.loads(raw)
    if data["schema"] != "institutional-lab/regime-migration-endpoints/v1":
        raise ValueError("unexpected development endpoint schema")
    cells = data["cells"]
    baseline.check_panel(cells)
    return {env: baseline.fit([c for c in cells if c["environment"] == env and c["exit_enabled"]])
            for env in baseline.ENVIRONMENTS}


def forecast_digest(forecasts):
    rows = [[m, p, i, j, str(v)] for (m, p, i, j), v in sorted(forecasts.items())]
    return sha256(baseline.encode(rows)).hexdigest()


def run_panel(design):
    cells = []
    for env, seed in product(baseline.ENVIRONMENTS, FRESH_SEEDS):
        config = IntegratedConfig(**design["settings"], environment=env, horizon=design["ticks"],
                                  exit_enabled=True)
        opening = set()
        for p in baseline.PLACEMENTS:
            case = placement.run_cell(config, seed, p)
            opening.add(case["opening_sha256"])
            count = endpoints.cell_counts(case)
            cells.append({
                "environment": env, "seed": seed, "placement": list(p), "exit_enabled": True,
                "opening_sha256": case["opening_sha256"], "trace_sha256": case["trace_sha256"],
                "endpoint_matrix": count["endpoint_matrix"], "linked_people": count["people"],
            })
        if len(opening) != 1:
            raise ArithmeticError("opening state changes across regime placements")
    return cells


def score_panel(cells, forecasts):
    expected = set(product(baseline.ENVIRONMENTS, FRESH_SEEDS, baseline.PLACEMENTS))
    seen = set()
    grouped = {(env, seed): [] for env, seed in product(baseline.ENVIRONMENTS, FRESH_SEEDS)}
    zero_cells = 0
    openings = {}
    for c in cells:
        k = c["environment"], c["seed"], tuple(c["placement"])
        if k not in expected or k in seen or c["exit_enabled"] is not True or type(c["seed"]) is not int:
            raise ValueError("invalid or duplicate fresh cell")
        seen.add(k)
        before = c["opening_sha256"]
        if (not isinstance(before, str) or len(before) != 64
                or openings.setdefault(k[:2], before) != before):
            raise ValueError("unmatched opening state in the fresh panel")
        matrix = c["endpoint_matrix"]
        if (len(matrix) != 3 or any(len(row) != 3 for row in matrix)
                or any(type(n) is not int or n < 0 for row in matrix for n in row)):
            raise ValueError("invalid fresh endpoint matrix")
        linked = c["linked_people"]
        movers = sum(matrix[i][j] for i in baseline.SITES for j in baseline.SITES if i != j)
        stayers = sum(matrix[i][i] for i in baseline.SITES)
        if (any(type(linked[m]) is not int or linked[m] < 0 for m in (
                "founders", "changed_site", "same_site_no_crossing", "same_site_returned",
                "founder_not_at_close"))
                or movers != linked["changed_site"]
                or stayers != linked["same_site_no_crossing"] + linked["same_site_returned"]
                or stayers + movers + linked["founder_not_at_close"] != linked["founders"]):
            raise ValueError("fresh matrix does not match linked founder counts")
        grouped[k[:2]].append(c)
        zero_cells += not movers
    if seen != expected:
        raise ValueError("incomplete fresh seed/placement panel")

    observed = {k: baseline.fold_by_origin(rows, forecasts[k[0]]) for k, rows in grouped.items()}
    return {
        "worlds": len(cells),
        "zero_eligible_worlds": zero_cells,
        "by_environment_seed": {f"{env}/{seed}": baseline.summarize([v])
                                for (env, seed), v in observed.items()},
        "by_environment": {env: baseline.summarize([v for k, v in observed.items() if k[0] == env])
                           for env in baseline.ENVIRONMENTS},
        "by_seed": {str(seed): baseline.summarize([v for k, v in observed.items() if k[1] == seed])
                    for seed in FRESH_SEEDS},
        "combined": baseline.summarize(list(observed.values())),
    }


def report():
    design = get_design()
    forecasts = fit_development()
    frozen = {env: forecast_digest(pred) for env, pred in forecasts.items()}
    cells = run_panel(design)
    return {
        "schema": "institutional-lab/regime-destination-replication/v1",
        "evidence": "Disjoint simulation seeds at fixed configuration, not survey or causal evidence",
        "development_endpoint_sha256": baseline.SOURCE_SHA256,
        "simulation_design_sha256": DESIGN_SHA256,
        "train_seeds": baseline.SEEDS,
        "test_seeds": FRESH_SEEDS,
        "training_worlds_per_environment": 24,
        "forecast_sha256_by_environment": frozen,
        "horizon_ticks": design["ticks"],
        "scope": "Exit enabled only; linked surviving opening founders with different closing sites",
        "results": score_panel(cells, forecasts),
        "cells": cells,
    }


if __name__ == "__main__":
    print(baseline.encode(report()).decode("ascii"), end="")
