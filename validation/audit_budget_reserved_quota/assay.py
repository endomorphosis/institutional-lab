"""Preflight a hard-cap audit quota without selecting by each case's cost."""
from bisect import bisect_right
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path
from random import Random

from validation.audit_budget_partial_identification import assay as base


def reserve(costs, budget):
    """Largest quota for which *every* subset fits; 0 may be unavoidable."""
    costs = tuple(costs)
    if (type(budget) is not int or budget < 0
            or any(type(c) is not int or c <= 0 for c in costs)):
        raise ValueError("expected a nonnegative budget and positive work")
    descending = list(accumulate(sorted(costs, reverse=True), initial=0))
    return bisect_right(descending, budget)-1


def heavy_mean_variance(n, h, k):
    """Conditional design variance of a binary mean under uniform k of n."""
    if not 1 <= k <= n or not 0 <= h <= n:
        raise ValueError("invalid finite population")
    return F((n-k)*h*(n-h), k*n*n*(n-1)) if n > 1 else F(0)


def replay(weights, prior):
    n, overhead = prior["fixed_sample_size"], prior["per_case_overhead_assumed"]
    threshold = prior["heavy_threshold_comparison_rows_inclusive"]
    if threshold != base.prior.HEAVY_THRESHOLD or prior["per_comparison_work_assumed"] != 1:
        raise ValueError("incompatible paired work contract")
    draws = prior["trials"]
    caps = [row["budget"] for row in prior["hard_caps"]]
    totals = [dict(quota=0, minimum=n, maximum=0, work=0, max_work=0,
                   variance=F(0), mean=F(0), heavy=0) for _ in caps]
    full_heavy = 0
    rng = Random(prior["seed"])
    for _ in range(draws):
        sample = rng.sample(weights, n)
        costs = [w+overhead for w in sample]
        heavy = [w >= threshold for w in sample]
        h = sum(heavy)
        full_heavy += h
        for cap, row in zip(caps, totals, strict=True):
            k = reserve(costs, cap)
            if k == 0:
                raise ValueError("zero inclusion for a planned draw; cannot estimate full target")
            spent = sum(costs[:k])
            kept = sum(heavy[:k])
            if spent > cap:
                raise ArithmeticError("preflight exceeded the cap")
            row["quota"] += k
            row["work"] += spent
            row["max_work"] = max(row["max_work"], spent)
            row["minimum"] = min(row["minimum"], k)
            row["maximum"] = max(row["maximum"], k)
            row["mean"] += F(kept, k)
            row["variance"] += heavy_mean_variance(n, h, k)
            row["heavy"] += kept
    if full_heavy != prior["full_review_control"]["reviewed_heavy_cases"]:
        raise ArithmeticError("planned paired draw does not match pinned run")
    for cap, row, old in zip(caps, totals, prior["hard_caps"], strict=True):
        yield dict(budget=cap, quota_range=[row["minimum"], row["maximum"]],
                   completed_occurrences=row["quota"], work_spent=row["work"],
                   max_realized_work=row["max_work"],
                   model_oracle_gap=F(full_heavy, draws*n)-base.B_RATE,
                   reserved_equal_draw_gap=row["mean"]/draws-base.B_RATE,
                   reserved_pooled_completed_gap=F(row["heavy"], row["quota"])-base.B_RATE,
                   prefix_pooled_completed_gap=F(old["reviewed_heavy_cases"], old["reviewed_cases"])-base.B_RATE,
                   prefix_completed_occurrences=old["reviewed_cases"],
                   prefix_work_spent=old["work_spent"],
                   oracle_conditional_design_variance=row["variance"]/(draws*draws))


def report():
    raw = base.prior.SOURCE.read_bytes()
    old = base.PRIOR.read_bytes()
    if sha256(raw).hexdigest() != base.prior.SOURCE_SHA256 or sha256(old).hexdigest() != base.PRIOR_SHA256:
        raise ValueError("pinned workload replay inputs changed")
    weights = base.prior.roster(json.loads(raw)["round_2"])
    contract = json.loads(old)["paired_observation_experiment"]
    return dict(schema="institutional-lab/audit-budget-reserved-quota/v1",
                scope="observed multiplicities; synthetic costs, profiles, quotas and paired review",
                previous_prefix_report_sha256=base.PRIOR_SHA256,
                workload_sha256=base.prior.SOURCE_SHA256,
                planned_draws=contract["trials"], cases_per_draw=contract["fixed_sample_size"],
                budgets=list(replay(weights, contract)))


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
