"""Paired ordered audits with a hard work cap and an oracle full review."""
import hashlib
import json
from itertools import accumulate, takewhile
from fractions import Fraction
from random import Random

from validation.audit_workload_budget.assay import SOURCE, SOURCE_SHA256, roster


HEAVY_THRESHOLD = 30


def affordable_count(costs, budget):
    """Stop permanently before the first case that cannot be fully reviewed."""
    return sum(1 for _ in takewhile(lambda work: work <= budget, accumulate(costs)))


def simulate(weights, sample_size, overhead, budgets, *, trials, seed):
    if (type(sample_size) is not int or not 1 <= sample_size <= len(weights)
            or type(overhead) is not int or overhead < 0
            or type(trials) is not int or trials <= 0
            or type(seed) is not int):
        raise ValueError("invalid sample size, overhead, trials or seed")
    if any(type(w) is not int or w <= 0 for w in weights):
        raise ValueError("case workloads must be positive integers")
    budgets = tuple(budgets)
    if any(type(b) is not int or b < 0 for b in budgets):
        raise ValueError("budgets must be nonnegative integers")
    # Each tuple records completed cases, heavier cases, work spent, and full draws.
    results = [[0, 0, 0, 0] for _ in budgets]
    full_heavy = 0
    rng = Random(seed)
    for _ in range(trials):
        ordered = rng.sample(weights, sample_size)
        heavy_prefix = [0, *accumulate(w >= HEAVY_THRESHOLD for w in ordered)]
        full_heavy += heavy_prefix[-1]
        costs = [overhead + w for w in ordered]
        for budget, row in zip(budgets, results):
            n = affordable_count(costs, budget)
            row[0] += n
            row[1] += heavy_prefix[n]
            row[2] += sum(costs[:n])
            row[3] += n == sample_size

    def scores(n, h):
        # Expected synthetic flag rates, not observed flags or rates in Colorado.
        # A's marker is exactly the heavy-work indicator. B marks independently
        # of workload at a fixed probability. Both use the same ordered cases.
        return {
            "a_expected_flag_rate": Fraction(h, n) if n else None,
            "b_expected_flag_rate": Fraction(81, 100) if n else None,
        }

    reviewed = sample_size * trials
    return {
        "fixed_sample_size": sample_size,
        "heavy_threshold_comparison_rows_inclusive": HEAVY_THRESHOLD,
        "per_case_overhead_assumed": overhead,
        "per_comparison_work_assumed": 1,
        "trials": trials,
        "seed": seed,
        "population": {
            "case_count": len(weights),
            "heavy_case_count": sum(w >= HEAVY_THRESHOLD for w in weights),
            **scores(len(weights), sum(w >= HEAVY_THRESHOLD for w in weights)),
        },
        "full_review_control": {
            "reviewed_cases": reviewed,
            "reviewed_heavy_cases": full_heavy,
            **scores(reviewed, full_heavy),
        },
        "hard_caps": [{
            "budget": b,
            "reviewed_cases": n,
            "reviewed_heavy_cases": h,
            "work_spent": w,
            "full_draws": f,
            **scores(n, h),
        } for b, (n, h, w, f) in zip(budgets, results)],
    }


def report():
    raw = SOURCE.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != SOURCE_SHA256:
        raise ValueError("upstream report bytes differ from the pinned input")
    snapshot = json.loads(raw)["round_2"]
    return {
        "scope": (
            "Observed workload mix; synthetic costs, caps, and workload-linked flags. "
            "No election or regime inference."
        ),
        "observed_source_report_sha256": digest,
        "paired_observation_experiment": simulate(
            roster(snapshot), 100, 10, (250, 1000, 4400, 4450, 4700),
            trials=4096, seed=2322026,
        ),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
