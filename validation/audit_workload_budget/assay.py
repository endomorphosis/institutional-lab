"""Fixed-size random verification workload under an explicitly synthetic cost."""

import hashlib
import json
from collections import Counter
from fractions import Fraction as F
from pathlib import Path
from random import Random


SOURCE = Path(__file__).resolve().parents[2] / "empirical/colorado_audit_exports/report.json"
SOURCE_SHA256 = "1ba67b799ae3210799edb957ed829b6a15478ac0533adbb36bd65cbe955e7c6a"


def roster(snapshot):
    """Read the aggregated row multiplicities, not any individual card records."""
    hist = sorted((int(k), value) for k, value in snapshot["cards_by_number_of_comparison_rows"].items())
    if any(k <= 0 or type(n) is not int or n <= 0 for k, n in hist):
        raise ValueError("workload counts must be positive integers")
    weights = [k for k, n in hist for _ in range(n)]
    if (len(weights) != snapshot["distinct_county_card_keys"]
            or sum(weights) != snapshot["comparison_rows"]):
        raise ValueError("workload histogram does not reconcile with export")
    return weights


def moments(records, sample_size, overhead):
    """Exact mean, finite-population variance, and support endpoints."""
    n = len(records)
    if type(sample_size) is not int or not 0 <= sample_size <= n or not n:
        raise ValueError("sample size outside nonempty roster")
    if type(overhead) is not int or overhead < 0:
        raise ValueError("overhead must be a nonnegative integer")
    if any(type(w) is not int or w <= 0 for w in records):
        raise ValueError("each workload must be a positive integer")
    k = sample_size
    mean = F(sum(records), n)
    population_variance = F(sum(w*w for w in records), n) - mean**2
    variance = F(k*(n-k), n-1)*population_variance if n > 1 else F(0)
    ordered = sorted(records)
    extrema = (sum(ordered[:k]), sum(ordered[n-k:]))
    return {
        "expected_total_cost": k*(mean+overhead),
        "variance_total_cost": variance,
        "least_possible_total_cost": extrema[0]+k*overhead,
        "greatest_possible_total_cost": extrema[1]+k*overhead,
    }


def simulate(records, sample_size, overhead, budgets, *, trials=4096, seed=2322026):
    """Replay full fixed-size draws; do not censor costly cases mid-sample."""
    model = moments(records, sample_size, overhead)
    if type(trials) is not int or trials <= 0 or type(seed) is not int:
        raise ValueError("trials must be positive and seed must be an integer")
    budgets = tuple(budgets)
    if any(type(b) is not int or b < 0 for b in budgets):
        raise ValueError("budgets must be nonnegative integers")
    rng = Random(seed)
    simulated = Counter(sum(rng.sample(records, sample_size)) + sample_size*overhead
                        for _ in range(trials))
    return {
        "fixed_sample_size": sample_size,
        "per_case_overhead_assumed": overhead,
        "per_comparison_work_assumed": 1,
        "synthetic_moments_and_support": model,
        "trials": trials,
        "seed": seed,
        "simulated_mean_total_cost": F(sum(w*n for w, n in simulated.items()), trials),
        "budget_checks": [{
            "budget": b,
            "mean_only_proxy_fits_budget": model["expected_total_cost"] <= b,
            "simulated_draws_fitting_budget": sum(n for w, n in simulated.items() if w <= b),
        } for b in budgets],
    }


def report():
    raw = SOURCE.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SOURCE_SHA256:
        raise ValueError("upstream report bytes differ from the pinned input")
    snapshot = json.loads(raw)["round_2"]
    return {
        "scope": "Observed workload mix with synthetic cost, budget and sampling; no election or regime inference.",
        "observed_source_report_sha256": digest,
        "observed_roster_size": snapshot["distinct_county_card_keys"],
        "observed_comparison_rows": snapshot["comparison_rows"],
        "fixed_random_draw_experiment": simulate(roster(snapshot), 100, 10, (4400, 4450, 4700)),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
