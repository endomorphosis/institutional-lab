"""Replay FY2026 grant weights at the retained and proposed FY2027 budgets."""

import json
from fractions import Fraction as F
from itertools import permutations

from empirical.borrowit_ct.audit import EXTRACT_SHA256, POOL, SOURCE, load
from empirical.borrowit_ct.marginal import one_loan, weights

BOARD_MINUTES = (
    "https://portal.ct.gov/csl/-/media/csl/meetings-and-agendas/slb05_26.pdf"
    "?hash=904576CE35A960DAF2325934064E69AD&rev=726465a8618a43c8bc5506f2e754ed0c"
)
RETAINED_DOLLARS = 703_638
UNADOPTED_CUT_DOLLARS = 140_727
ALTERNATIVE_DOLLARS = RETAINED_DOLLARS - UNADOPTED_CUT_DOLLARS
HYPOTHETICAL_COST_CENTS = 35
EXAMPLE_LENDER = "Darien - Darien Library"
EXAMPLE_HOME = (
    "Manchester - Manchester Public Library",
    "Bethlehem - Bethlehem Public Library",
)


def rescale(incidence_cents, budget_dollars):
    """Both halves scale by the budget ratio; amounts remain exact and unrounded."""
    if type(incidence_cents) not in (int, F):
        raise ValueError("incidence must be exact")
    if type(budget_dollars) is not int or budget_dollars < 0:
        raise ValueError("nonnegative integer dollar budget required")
    return F(100*budget_dollars, 2*POOL)*incidence_cents


def _scan(rows):
    g = sum(l for l, _ in rows.values())
    p = sum(max(0, n) for _, n in rows.values())
    totals = {"both": 0, "retained_only": 0, "proposed_only": 0, "neither": 0}
    examples = {}
    for lender, home in permutations(rows, 2):
        marginal = one_loan(rows[lender], rows[home], g, p)["lender_total_cents_delta"]
        retained = rescale(marginal, RETAINED_DOLLARS)
        proposed = rescale(marginal, ALTERNATIVE_DOLLARS)
        keep = retained > HYPOTHETICAL_COST_CENTS
        cut = proposed > HYPOTHETICAL_COST_CENTS
        key = ("both" if cut else "retained_only") if keep else ("proposed_only" if cut else "neither")
        totals[key] += 1
        if lender == EXAMPLE_LENDER and home in EXAMPLE_HOME:
            examples[home] = {
                "lender": lender,
                "retained_marginal_grant_cents": retained,
                "proposed_marginal_grant_cents": proposed,
                "pass_at_retained_budget": keep,
                "pass_at_proposed_budget": cut,
            }
    # For a single common cost c, strict incentives pass both retained witnesses
    # but only Manchester at the proposed budget precisely in [lo, hi).
    lo = examples[EXAMPLE_HOME[1]]["proposed_marginal_grant_cents"]
    hi = min(examples[EXAMPLE_HOME[0]]["proposed_marginal_grant_cents"],
             *(r["retained_marginal_grant_cents"] for r in examples.values()))
    return {
        "pair_scenarios": sum(totals.values()),
        "grant_only_threshold_class_counts": totals,
        "examples_by_patrons_home_library": examples,
        "common_cost_interval_for_selective_reversal_cents_lower_inclusive_upper_exclusive": [lo, hi],
    }


def report():
    if RETAINED_DOLLARS*100 != 2*POOL:
        raise ValueError("FY2026 baseline grant pools differ from the retained FY2027 amount")
    rows = load()
    return {
        "scope": "Unadopted budget, fixed FY2026 loan counts; not a behavior or welfare estimate.",
        "source_weights": SOURCE,
        "source_projection_sha256": EXTRACT_SHA256,
        "source_budget_decision": BOARD_MINUTES,
        "retained_total_dollars": RETAINED_DOLLARS,
        "proposed_cut_dollars": UNADOPTED_CUT_DOLLARS,
        "proposal_status": "did not advance",
        "proposed_total_dollars": ALTERNATIVE_DOLLARS,
        "proposed_exact_each_pool_cents": 50*ALTERNATIVE_DOLLARS,
        "hypothetical_avoidable_cost_cents": HYPOTHETICAL_COST_CENTS,
        "raw_gross_and_recomputed_net": _scan(weights(rows, False)),
        "one_row_reconciliation_sensitivity": _scan(weights(rows, True)),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
