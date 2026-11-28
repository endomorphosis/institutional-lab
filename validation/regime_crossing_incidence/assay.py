"""Freeze development-only probabilities of first crossing and check fresh seeds."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from validation.regime_migration_risk_set import assay as risk

HERE = Path(__file__).resolve().parent
TRAINING_SHA256 = "17a4a7a36e100010f6f4a7e1c49041d6a6219f85dccdb3e8379e7dad7707ba2a"
TARGET_SEEDS = (900, 901, 902, 903)
METHODS = {
    "landmark_only": None,
    "benefit_split": "refreshed_score",
    "screened_split": "refreshed_screened",
}
FROZEN = {
    "2": {"landmark_only": {"all": "12/55"},
          "benefit_split": {"off": "33/383", "on": "88/169"},
          "screened_split": {"off": "23/232", "on": "75/88"}},
    "3": {"landmark_only": {"all": "51/472"},
          "benefit_split": {"off": "3/61", "on": "37/169"},
          "screened_split": {"off": "3/103", "on": "20/31"}},
}


def validate_panel(cells, seeds):
    expected = set(product(risk.base.ENVIRONMENTS, seeds, risk.base.PLACEMENTS))
    seen = set()
    for c in cells:
        key = c["environment"], c["seed"], tuple(c["placement"])
        if key not in expected or key in seen or type(c["seed"]) is not int:
            raise ValueError("unexpected or duplicate seed/placement/environment")
        seen.add(key)
        if c["rows"].keys() != {str(t) for t in risk.LANDMARKS}:
            raise ValueError("unexpected landmark frame")
    if seen != expected:
        raise ValueError("incomplete crossing panel")


def totals(rows, feature):
    categories = dict.fromkeys(risk.OUTCOMES, 0)
    on_n = on_k = 0
    for row in rows:
        a = row["outcomes"]
        if set(a) - categories.keys() or any(type(n) is not int or n < 0 for n in a.values()):
            raise ValueError("outcomes must be nonnegative integer counts")
        for k, n in a.items():
            categories[k] += n
        if feature is not None:
            tilt = row["tilts"][feature]
            if set(tilt) != {"hit", "miss", "noncross"} or any(
                    type(n) is not int or n < 0 for n in tilt.values()):
                raise ValueError("tilts must be nonnegative integer counts")
            crosses = sum(a.get(k, 0) for k in risk.OUTCOMES[:2])
            h = tilt["hit"] + tilt["miss"]
            if h > crosses or tilt["noncross"] > sum(a.values()) - crosses:
                raise ValueError("tilts disagree with exposure risk set")
            on_k += h
            on_n += h + tilt["noncross"]
    n = sum(categories.values())
    k = sum(categories[outcome] for outcome in risk.OUTCOMES[:2])
    bins = {"all": (n, k)} if feature is None else {
        "off": (n-on_n, k-on_k), "on": (on_n, on_k)}
    return categories, bins


def fit(cells):
    validate_panel(cells, risk.SEEDS)
    return {str(t): {m: {g: str(F(k+1, n+2)) for g, (n, k) in
                          totals([c["rows"][str(t)] for c in cells], f)[1].items()}
                     for m, f in METHODS.items()} for t in risk.LANDMARKS}


def training_forecasts():
    raw = (risk.HERE / "report.json").read_bytes()
    if sha256(raw).hexdigest() != TRAINING_SHA256:
        raise ValueError("risk-set development archive hash mismatch")
    d = json.loads(raw)
    if (d["schema"] != "institutional-lab/regime-migration-risk-set/v1"
            or tuple(d["seeds"]) != risk.SEEDS or tuple(d["landmarks"]) != risk.LANDMARKS
            or d["followup_inclusive_ticks"] != risk.HORIZON
            or d["design_sha256"] != risk.pinned.DESIGN_SHA256
            or set(TARGET_SEEDS) & set(risk.SEEDS)):
        raise ValueError("development and target observation frames disagree")
    estimated = fit(d["cells"])
    if estimated != FROZEN:
        raise ArithmeticError("development fit disagrees with published freeze")
    return estimated


def binary_total(n, k, p):
    return k*(1-p)**2 + (n-k)*p**2


def score(rows, forecasts):
    methods = {}
    outcomes, overall = totals(rows, None)
    n = overall["all"][0]
    for m, feature in METHODS.items():
        _, counts = totals(rows, feature)
        groups = {}
        loss = expected = F(0)
        for label, (size, observed) in counts.items():
            value = F(forecasts[m][label])
            loss += binary_total(size, observed, value)
            expected += size*value
            groups[label] = dict(exposures=size, crossings=observed, probability=str(value))
        methods[m] = dict(bins=groups, binary_brier=str(loss/n) if n else None,
                          mean_predicted_incidence=str(expected/n) if n else None)
    if n:
        base = F(methods["landmark_only"]["binary_brier"])
        for m in methods.values():
            m["delta_from_landmark_only"] = str(F(m["binary_brier"])-base)
    else:
        for m in methods.values():
            m["delta_from_landmark_only"] = None
    return dict(exposures=n, outcomes=outcomes, methods=methods)


def evaluate(cells, forecasts):
    validate_panel(cells, TARGET_SEEDS)

    def by_clock(rows):
        return {str(t): score([r["rows"][str(t)] for r in rows], forecasts[str(t)])
                for t in risk.LANDMARKS}

    return {
        "by_landmark": by_clock(cells),
        "by_seed": {str(s): by_clock([c for c in cells if c["seed"] == s])
                    for s in TARGET_SEEDS},
        "by_environment": {e: by_clock([c for c in cells if c["environment"] == e])
                           for e in risk.base.ENVIRONMENTS},
    }


def report():
    forecasts = training_forecasts()
    cells = risk.simulate_panel(TARGET_SEEDS)
    return dict(schema="institutional-lab/regime-crossing-incidence/v1",
                status="Synthetic disjoint-seed binary crossing test; no real hazard estimate",
                development_sha256=TRAINING_SHA256, design_sha256=risk.pinned.DESIGN_SHA256,
                training_seeds=risk.SEEDS, test_seeds=TARGET_SEEDS, worlds=len(cells),
                landmarks=risk.LANDMARKS, followup_inclusive_ticks=risk.HORIZON,
                forecast_sha256=sha256(risk.base.encode(forecasts)).hexdigest(),
                frozen_probabilities=forecasts, **evaluate(cells, forecasts), cells=cells)


if __name__ == "__main__":
    print(risk.base.encode(report()).decode("ascii"), end="")
