"""Stress-test reused audit labels without invalidating direct reviews."""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate
from bisect import bisect_right
import json
from pathlib import Path
from random import Random

from validation.audit_budget_partial_identification import assay as paired

LINKED = Path(paired.__file__).with_name("report.json")
LINKED_SHA256 = "7c4077c37ddbe4b4e03e6a92d124b2191594ef90822482aa475280815259975c"
GRID = (0, 1, 5, 10, 20, 25, 50, 100)


def stress(total, missing, mass, groups):
    """Return sharp endpoint paths after invalidating up to k carried-label groups.

    Each group is (number of carried occurrences, claimed paired difference).
    Direct-review differences remain fixed. Unknowns have marginal support [-1,1].
    """
    groups = tuple(groups)
    if (type(total) is not int or type(missing) is not int or total <= 0
            or not 0 <= missing <= total or not abs(mass) <= total-missing
            or any(type(n) is not int or n <= 0 or not -1 <= d <= 1 for n, d in groups)):
        raise ValueError("invalid observation counts or label")
    carried_mass = sum(n*d for n, d in groups)
    direct = total-missing-sum(n for n, _ in groups)
    if direct < 0 or not abs(mass-carried_mass) <= direct:
        raise ValueError("carried counts inconsistent with direct support")
    downside = sorted((n*(1+d) for n, d in groups), reverse=True)
    upside = sorted((n*(1-d) for n, d in groups), reverse=True)
    loss = [0, *accumulate(downside)]
    gain = [0, *accumulate(upside)]

    def interval(k):
        if type(k) is not int or k < 0:
            raise ValueError("expected nonnegative integer group budget")
        j = min(k, len(groups))
        return [(F(mass)-missing-loss[j])/total, (F(mass)+missing+gain[j])/total]

    return interval


def replay(weights, contract, earlier):
    caps = [row["budget"] for row in contract["hard_caps"]]
    if caps != [row["budget"] for row in earlier] or caps != sorted(set(caps)):
        raise ValueError("budget grid mismatch")
    overhead = contract["per_case_overhead_assumed"]
    threshold = contract["heavy_threshold_comparison_rows_inclusive"]
    size = contract["fixed_sample_size"]
    if threshold != paired.prior.HEAVY_THRESHOLD or contract["per_comparison_work_assumed"] != 1:
        raise ValueError("workload rule mismatch")
    rng = Random(contract["seed"])
    all_counts, direct = Counter(), [Counter() for _ in caps]
    for _ in range(contract["trials"]):
        order = rng.sample(range(len(weights)), size)
        all_counts.update(order)
        prefix = list(accumulate(weights[i]+overhead for i in order))
        for b, cap in enumerate(caps):
            direct[b].update(order[:bisect_right(prefix, cap)])
    diffs = tuple(F(w >= threshold)-paired.B_RATE for w in weights)
    total = sum(all_counts.values())
    for cap, seen, old in zip(caps, direct, earlier, strict=True):
        missing = total-sum(all_counts[i] for i in seen)
        direct_n = sum(seen.values())
        mass = sum(all_counts[i]*diffs[i] for i in seen)
        groups = [(all_counts[i]-n, diffs[i]) for i, n in seen.items() if all_counts[i] > n]
        interval = stress(total, missing, mass, groups)
        linked = list(map(F, old["linked_occurrences"]["bounds"]))
        anonymous = list(map(F, old["anonymous_occurrences"]["bounds"]))
        if interval(0) != linked or interval(len(groups)) != anonymous:
            raise ArithmeticError("stress endpoints do not recover pinned comparison")
        # The integer path is monotone; search only the positive-lower endpoint.
        lo, hi = 0, len(groups)+1
        while lo < hi:
            mid = (lo+hi)//2
            if interval(mid)[0] <= 0:
                hi = mid
            else:
                lo = mid+1
        loss = lo if lo <= len(groups) else None
        grid = sorted({k for k in GRID if k <= len(groups)}
                      | {len(groups)}
                      | ({loss-1, loss} if loss else set()))
        yield dict(budget=cap, occurrences=total, directly_verified_occurrences=direct_n,
                   wholly_unseen_occurrences=missing, carried_occurrences=total-direct_n-missing,
                   carried_label_groups=len(groups), first_k_without_positive_guarantee=loss,
                   bounds_by_k=[dict(k=k, bounds=interval(k)) for k in grid])


def report():
    raw = paired.prior.SOURCE.read_bytes()
    prior = paired.PRIOR.read_bytes()
    linked = LINKED.read_bytes()
    if any(sha256(b).hexdigest() != h for b, h in (
        (raw, paired.prior.SOURCE_SHA256), (prior, paired.PRIOR_SHA256), (linked, LINKED_SHA256)
    )):
        raise ValueError("pinned replay inputs changed")
    weights = paired.prior.roster(json.loads(raw)["round_2"])
    return dict(schema="institutional-lab/audit-budget-noisy-linkage/v1",
                scope="conditional synthetic sensitivity; empirical input is workload multiplicity only",
                invalidation="up to k observed stable keys; all carried appearances per key may be wrong; direct reviews unaffected",
                paired_contrast_support=[-1, 1],
                prior_linked_report_sha256=LINKED_SHA256,
                workload_sha256=paired.prior.SOURCE_SHA256,
                budgets=list(replay(weights, json.loads(prior)["paired_observation_experiment"],
                                    json.loads(linked)["budgets"])))


if __name__ == "__main__":
    print(json.dumps(report(), default=str, sort_keys=True, indent=2))
