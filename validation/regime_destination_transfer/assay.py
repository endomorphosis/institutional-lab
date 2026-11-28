"""Seed-held-out scoring for conditional destinations in fixed synthetic worlds."""
from __future__ import annotations

from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parent.parent / "regime_migration_endpoints" / "report.json"
SOURCE_SHA256 = "2f3cf46a8102822b4327a4aa91ac120c63158d68fad87b4536def9b3e96beca1"
SITES = (0, 1, 2)
REGIMES = ("neo_monarchy", "resident_vote", "hereditary")
SEEDS = (880, 881, 882, 883)
ENVIRONMENTS = ("abundant", "constrained")
PLACEMENTS = tuple(permutations(REGIMES))
METHODS = ("uniform", "pooled_inbound_site", "origin_site", "origin_regime")


def encode(data):
    return (json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n").encode("ascii")


def check_panel(cells):
    """Check full permutations and both arms; never drop an empty test fold."""
    expected = set(product(ENVIRONMENTS, SEEDS, PLACEMENTS, (False, True)))
    seen = set()
    for c in cells:
        key = c["environment"], c["seed"], tuple(c["placement"]), c["exit_enabled"]
        if (key not in expected or key in seen or type(c["exit_enabled"]) is not bool
                or type(c["seed"]) is not int):
            raise ValueError("invalid or duplicate environment/seed/placement/arm")
        seen.add(key)
        m = c["endpoint_matrix"]
        if (len(m) != 3 or any(len(row) != 3 for row in m)
                or any(type(n) is not int or n < 0 for row in m for n in row)):
            raise ValueError("expected a 3×3 nonnegative integer endpoint matrix")
        changed = sum(m[i][j] for i in SITES for j in SITES if i != j)
        if changed != c["people"]["changed_site"] or (not c["exit_enabled"] and changed):
            raise ValueError("off-diagonal counts disagree with the linked endpoint frame")
    if seen != expected:
        raise ValueError("incomplete endpoint panel")


def fit(cells):
    """Only off-diagonal training endpoints; add one per eligible destination."""
    inbound, physical, regime = Counter(), Counter(), Counter()
    for c in cells:
        p, m = c["placement"], c["endpoint_matrix"]
        for i in SITES:
            for j in SITES:
                if i != j:
                    inbound[j] += m[i][j]
                    physical[i, j] += m[i][j]
                    regime[p[i], p[j]] += m[i][j]

    forecasts = {}
    for p in PLACEMENTS:
        for i in SITES:
            support = [j for j in SITES if j != i]
            for method, counts in zip(METHODS, (
                [0 for j in support], [inbound[j] for j in support],
                [physical[i, j] for j in support], [regime[p[i], p[j]] for j in support]
            )):
                denominator = sum(counts) + len(support)
                for j, count in zip(support, counts):
                    forecasts[method, p, i, j] = Fraction(count + 1, denominator)
    return forecasts


def brier_for_outcome(forecast, method, placement, origin, realized):
    return sum((forecast[method, placement, origin, j] - (j == realized)) ** 2
               for j in SITES if j != origin)


def fold_by_origin(target, forecasts):
    counts = Counter(dict.fromkeys(SITES, 0))
    loss = {m: dict.fromkeys(SITES, Fraction(0)) for m in METHODS}
    for c in target:
        p, matrix = tuple(c["placement"]), c["endpoint_matrix"]
        for i in SITES:
            for j in SITES:
                if i == j:
                    continue
                count = matrix[i][j]
                counts[i] += count
                for method in METHODS:
                    loss[method][i] += count * brier_for_outcome(forecasts, method, p, i, j)
    return counts, loss


def summarize(fold_totals):
    counts = {i: sum(row[0][i] for row in fold_totals) for i in SITES}
    total = sum(counts.values())
    scores = {}
    deltas = {}
    origin_scores = {}
    for method in METHODS:
        by_origin = {i: sum(row[1][method][i] for row in fold_totals) for i in SITES}
        origin_scores[method] = {str(i): str(by_origin[i] / counts[i]) if counts[i] else None
                                 for i in SITES}
        scores[method] = {
            "mover_pooled": sum(by_origin.values()) / total if total else None,
            # An unsupported origin makes this estimand unavailable, not 0 or 1/2.
            "equal_physical_origin": (sum(by_origin[i] / counts[i] for i in SITES) / len(SITES)
                                      if all(counts.values()) else None),
        }
    for method in METHODS:
        if method != "origin_site":
            deltas[method] = {estimand: str(value - scores["origin_site"][estimand])
                              if value is not None else None
                              for estimand, value in scores[method].items()}
    return {
        "endpoint_movers": total,
        "movers_by_physical_origin": {str(i): n for i, n in counts.items()},
        "scores": {m: {e: str(v) if v is not None else None for e, v in s.items()}
                   for m, s in scores.items()},
        "paired_score_minus_origin_site": deltas,
        "scores_by_physical_origin": origin_scores,
    }


def evaluate(cells):
    check_panel(cells)
    active = [c for c in cells if c["exit_enabled"]]
    folds = {}
    summaries = {}
    all_totals = []
    seed_totals = {seed: [] for seed in SEEDS}
    for env in ENVIRONMENTS:
        env_cells = [c for c in active if c["environment"] == env]
        env_totals = []
        for seed in SEEDS:
            train = [c for c in env_cells if c["seed"] != seed]
            target = [c for c in env_cells if c["seed"] == seed]
            forecasts = fit(train)
            scored = fold_by_origin(target, forecasts)
            env_totals.append(scored)
            seed_totals[seed].append(scored)
            forecast_payload = [[m, p, i, j, str(value)]
                                for (m, p, i, j), value in sorted(forecasts.items())]
            folds[f"{env}/{seed}"] = {
                "training_seeds": sorted({c["seed"] for c in train}),
                "test_seed": seed,
                "training_worlds": len(train),
                "test_worlds": len(target),
                "forecast_sha256": sha256(encode(forecast_payload)).hexdigest(),
                **summarize([scored]),
            }
        summaries[env] = summarize(env_totals)
        all_totals.extend(env_totals)
    return {
        "folds": folds,
        "by_environment": summaries,
        "by_held_out_seed": {str(seed): summarize(rows) for seed, rows in seed_totals.items()},
        "combined": summarize(all_totals),
        "exit_off": {"worlds": len(cells) - len(active), "endpoint_movers": 0, "score": None},
    }


def report():
    raw = SOURCE.read_bytes()
    digest = sha256(raw).hexdigest()
    if digest != SOURCE_SHA256:
        raise ValueError("endpoint report differs from the pinned simulation artifact")
    data = json.loads(raw)
    if data["schema"] != "institutional-lab/regime-migration-endpoints/v1":
        raise ValueError("unexpected endpoint source schema")
    return {
        "schema": "institutional-lab/regime-destination-transfer/v1",
        "evidence": "Retrospective synthetic benchmark, not an empirical or causal regime estimate",
        "source_sha256": digest,
        "horizon_ticks": 8,
        "training_pseudocount_per_destination": 1,
        **evaluate(data["cells"]),
    }


if __name__ == "__main__":
    print(encode(report()).decode("ascii"), end="")
