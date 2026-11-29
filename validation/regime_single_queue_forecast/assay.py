"""Forecast first crossings in the next queue, not in a two-queue window."""
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

from validation.regime_crossing_timing import assay as timing

HERE = Path(__file__).resolve().parent
incidence, risk = timing.incidence, timing.risk
TARGET_SEEDS = (908, 909, 910, 911)
DEVELOPMENT_SHA256 = "b85756984629261081d6ccd5f23f88552b2893f07c28b26b1aff391204892b5f"
FREEZE_SHA256 = "380838a0d249a1084c2f05688f342bc059e27a5d66f2cd2cca97eff3e5cc518d"


def counts(rows):
    """Stale and current queue-3 partitions describe the same risk members."""
    current = {}
    for t in ("2", "3"):
        total = timing.summarize([row[t] for row in rows])
        fresh = {b: [g["exposures"], g["current_cross"]] for b, g in total.items()}
        current[t] = {
            "baseline": {"all": [sum(v[i] for v in fresh.values()) for i in (0, 1)]},
            "current_screen": fresh,
        }
        if t == "2":
            stale = {b: [g["next_queue_risk"], sum(h["next_cross"] for h in g["next"].values())]
                     for b, g in total.items()}
    if [sum(v[i] for v in stale.values()) for i in (0, 1)] != current["3"]["baseline"]["all"]:
        raise ArithmeticError("queue-3 comparison has unequal risk or event totals")
    current["3"]["stale_screen"] = stale
    return current


def load_freeze():
    raw = (HERE / "freeze.json").read_bytes()
    archive = (timing.HERE / "report.json").read_bytes()
    if sha256(raw).hexdigest() != FREEZE_SHA256 or sha256(archive).hexdigest() != DEVELOPMENT_SHA256:
        raise ValueError("freeze or development archive digest mismatch")
    freeze, development = json.loads(raw), json.loads(archive)
    prior = set(timing.SEEDS) | set(incidence.TARGET_SEEDS) | set(risk.SEEDS)
    if (tuple(freeze["target_seeds"]) != TARGET_SEEDS or set(TARGET_SEEDS) & prior
            or tuple(freeze["training_seeds"]) != timing.SEEDS
            or tuple(development["seeds"]) != timing.SEEDS
            or freeze["development_report_sha256"] != DEVELOPMENT_SHA256
            or freeze["design_sha256"] != development["design_sha256"]
            or freeze["design_sha256"] != risk.pinned.DESIGN_SHA256
            or development["schema"] != "institutional-lab/regime-crossing-timing/v1"):
        raise ValueError("development and target design mismatch")
    incidence.validate_panel(development["cells"], timing.SEEDS)
    for row in development["cells"]:
        timing.check_landmark_bridge(row["timing"]["2"], row["timing"]["3"])
        for t, bins in row["timing"].items():
            timing.reconcile(bins, row["rows"][t])
    if counts([row["timing"] for row in development["cells"]]) != freeze["counts"]:
        raise ArithmeticError("archived development counts differ from freeze")
    return freeze


def probabilities(freeze):
    return {t: {m: {b: str(F(k+1, n+2)) for b, (n, k) in bins.items()}
                for m, bins in methods.items()} for t, methods in freeze["counts"].items()}


def score(observed, frozen):
    report = {}
    for t, methods in observed.items():
        n, k = methods["baseline"]["all"]
        scores = {}
        for method, bins in methods.items():
            if (any(not 0 <= crossed <= size for size, crossed in bins.values())
                    or [sum(v[i] for v in bins.values()) for i in (0, 1)] != [n, k]):
                raise ValueError("invalid risk partition")
            ps = {b: F(p) for b, p in frozen[t][method].items()}
            loss = sum(incidence.binary_total(size, crossed, ps[b])
                       for b, (size, crossed) in bins.items())
            expected = sum(size*ps[b] for b, (size, _) in bins.items())
            scores[method] = dict(counts=bins, mean_prediction=str(F(expected, n)) if n else None,
                                  binary_brier=str(F(loss, n)) if n else None)
        report[t] = dict(exposures=n, crossings=k, observed_rate=str(F(k, n)) if n else None,
                         methods=scores)
        fresh = scores["current_screen"]["binary_brier"]
        contrasts = ["baseline"] + (["stale_screen"] if t == "3" else [])
        report[t]["current_minus"] = {
            m: str(F(fresh) - F(scores[m]["binary_brier"])) if n else None for m in contrasts}
    return report


def report():
    freeze = load_freeze()
    forecasts = probabilities(freeze)
    two_queue = incidence.training_forecasts()
    cells = []
    for env, seed, p, case, snapshots in risk.observed_panel(TARGET_SEEDS, timing.TimingWorld):
        original = risk.score_case(case, snapshots)
        bins = {str(t): timing.one_timing(case, snapshots, t) for t in risk.LANDMARKS}
        timing.check_landmark_bridge(bins["2"], bins["3"])
        for t, values in bins.items():
            timing.reconcile(values, original[t])
        cells.append(dict(environment=env, seed=seed, placement=list(p),
                          trace_sha256=case["trace_sha256"], rows=original, timing=bins))
    incidence.validate_panel(cells, TARGET_SEEDS)

    def summary(rows):
        return score(counts([r["timing"] for r in rows]), forecasts)

    return dict(schema="institutional-lab/regime-single-queue-forecast/v1",
                status="Synthetic held-out forecast; no empirical hazard or causal estimate",
                freeze_sha256=FREEZE_SHA256, design_sha256=freeze["design_sha256"],
                training_seeds=freeze["training_seeds"], target_seeds=TARGET_SEEDS,
                primary=freeze["primary"], frozen_probabilities=forecasts,
                pooled=summary(cells),
                by_seed={str(s): summary([c for c in cells if c["seed"] == s]) for s in TARGET_SEEDS},
                by_environment={e: summary([c for c in cells if c["environment"] == e])
                                for e in risk.base.ENVIRONMENTS},
                separate_two_queue_diagnostic={
                    str(t): incidence.score([c["rows"][str(t)] for c in cells], two_queue[str(t)])
                    for t in risk.LANDMARKS},
                cells=[dict(environment=c["environment"], seed=c["seed"], placement=c["placement"],
                            trace_sha256=c["trace_sha256"], counts=counts([c["timing"]])) for c in cells])


if __name__ == "__main__":
    print(risk.base.encode(report()).decode("ascii"), end="")
