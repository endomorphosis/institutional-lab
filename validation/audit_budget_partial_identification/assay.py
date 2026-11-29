"""Sharp missing-pair bounds for budget-censored synthetic audit contrasts."""
from bisect import bisect_right
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate
import json
from pathlib import Path
from random import Random

from validation.audit_budget_censoring import assay as prior

PRIOR = Path(prior.__file__).with_name("report.json")
PRIOR_SHA256 = "1ad1bdd65838a6288fdf6eaf011116400c93c50445a6ce58dd1a060e7d022ed0"
B_RATE = F(81, 100)


def bounds(total, known, observed_difference):
    """A-B in [-1,1] per unidentified pair; counts may be repeated weights."""
    if (type(total) is not int or type(known) is not int or total < 1
            or not 0 <= known <= total or not -known <= observed_difference <= known):
        raise ValueError("invalid matched observation totals")
    missing = total-known
    lo = (F(observed_difference)-missing)/total
    hi = (F(observed_difference)+missing)/total
    return dict(total=total, identified=known, unidentified=missing,
                observed_difference=F(observed_difference),
                bounds=[lo, hi],
                sign=("strictly_positive" if lo > 0 else "strictly_negative" if hi < 0
                      else "zero" if lo == hi == 0 else "not_strictly_identified"))


def summarize_target(total, seen, heavy, truth_heavy):
    if not 0 <= heavy <= seen or not 0 <= truth_heavy-heavy <= total-seen:
        raise ArithmeticError("generated full outcomes conflict with observed support")
    result = bounds(total, seen, heavy-B_RATE*seen)
    truth = F(truth_heavy, total)-B_RATE  # oracle, not used by bounds
    if not result["bounds"][0] <= truth <= result["bounds"][1]:
        raise ArithmeticError("paired bound excludes oracle")
    return dict(**result, oracle_difference=truth)


def replay(weights, contract):
    n, m = len(weights), contract["fixed_sample_size"]
    overhead = contract["per_case_overhead_assumed"]
    threshold = contract["heavy_threshold_comparison_rows_inclusive"]
    if threshold != prior.HEAVY_THRESHOLD or contract["per_comparison_work_assumed"] != 1:
        raise ValueError("unsupported pinned workload contract")
    budgets = tuple(row["budget"] for row in contract["hard_caps"])
    if not budgets or tuple(sorted(set(budgets))) != budgets:
        raise ValueError("expected distinct increasing budgets")
    draws, observed = Counter(), [Counter() for _ in budgets]
    work, complete = [0]*len(budgets), [0]*len(budgets)
    rng = Random(contract["seed"])
    for _ in range(contract["trials"]):
        chosen = rng.sample(range(n), m)
        draws.update(chosen)
        prefix = list(accumulate(weights[i]+overhead for i in chosen))
        for k, cap in enumerate(budgets):
            size = bisect_right(prefix, cap)
            observed[k].update(chosen[:size])
            work[k] += prefix[size-1] if size else 0
            complete[k] += size == m

    def heavy_mass(c):
        return sum(w for i, w in c.items() if weights[i] >= threshold)

    def size_and_heavy(c):
        return sum(c.values()), heavy_mass(c)

    p_n, p_h = size_and_heavy(draws)
    r_h = sum(w >= threshold for w in weights)
    old = contract["full_review_control"]
    if (p_n, p_h) != (old["reviewed_cases"], old["reviewed_heavy_cases"]):
        raise ArithmeticError("full paired draw does not match earlier report")
    if (n, r_h) != (contract["population"]["case_count"], contract["population"]["heavy_case_count"]):
        raise ArithmeticError("pinned roster does not reconcile")
    results = []
    for j, (cap, seen, old) in enumerate(zip(budgets, observed, contract["hard_caps"], strict=True)):
        k, h = size_and_heavy(seen)
        if (k, h, work[j], complete[j]) != (old["reviewed_cases"], old["reviewed_heavy_cases"],
                                                  old["work_spent"], old["full_draws"]):
            raise ArithmeticError("prefix replay differs from earlier report")
        linked = {i: draws[i] for i in seen}
        lk, lh = size_and_heavy(linked)
        a = summarize_target(p_n, k, h, p_h)
        b = summarize_target(p_n, lk, lh, p_h)
        c = summarize_target(n, len(seen), sum(weights[i] >= threshold for i in seen), r_h)
        if not a["bounds"][0] <= b["bounds"][0] <= b["bounds"][1] <= a["bounds"][1]:
            raise ArithmeticError("linking expanded the same-target interval")
        results.append(dict(budget=cap, anonymous_occurrences=a, linked_occurrences=b,
                            stable_roster=c, completed_only_difference=F(h, k)-B_RATE if k else None))
    return results


def report():
    new = PRIOR.read_bytes()
    raw = prior.SOURCE.read_bytes()
    if sha256(new).hexdigest() != PRIOR_SHA256 or sha256(raw).hexdigest() != prior.SOURCE_SHA256:
        raise ValueError("budget / workload archive digest mismatch")
    old = json.loads(new)["paired_observation_experiment"]
    weights = prior.roster(json.loads(raw)["round_2"])
    return dict(schema="institutional-lab/audit-budget-partial-identification/v1",
                scope="paired synthetic expectations with actual workload multiplicities; no observed flags or audit effect",
                prior_report_sha256=PRIOR_SHA256, observed_workload_sha256=prior.SOURCE_SHA256,
                budgets=replay(weights, old))


if __name__ == "__main__":
    print(json.dumps(report(), default=str, sort_keys=True, indent=2))
