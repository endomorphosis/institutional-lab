"""Fixed-pool fiscal incidence of one hypothetical additional two-ended loan."""

import json
from fractions import Fraction as F
from itertools import permutations

from empirical.borrowit_ct.audit import EXTRACT_SHA256, POOL, SOURCE, load


def weights(rows, reconcile):
    """Gross count and signed lending less borrowing, with an explicit sensitivity."""
    if type(reconcile) is not bool:
        raise ValueError("explicit reconciliation choice required")
    out = {}
    for row in rows:
        name = row["town_library"]
        if name in out:
            raise ValueError("an endpoint label must identify one row")
        gross = row["borrowed"] + row["net_loans"] if reconcile else row["lent"]
        if gross < 0:
            raise ValueError("negative gross count")
        out[name] = gross, gross-row["borrowed"]
    return out


def one_loan(lender, home, gross_total, positive_total):
    """Distinct endpoints: the lending row lends one and the home row borrows one."""
    l, ln = lender
    h, hn = home
    post_positive = positive_total + (ln >= 0) - (hn > 0)
    if min(gross_total, positive_total, post_positive) <= 0:
        raise ValueError("positive totals required to allocate both pools")
    l_gross = F(POOL*(l+1), gross_total+1) - F(POOL*l, gross_total)
    h_gross = F(POOL*h, gross_total+1) - F(POOL*h, gross_total)
    l_bonus = F(POOL*max(0, ln+1), post_positive) - F(POOL*max(0, ln), positive_total)
    h_bonus = F(POOL*max(0, hn-1), post_positive) - F(POOL*max(0, hn), positive_total)
    return {
        "positive_net_pool_weight_delta": post_positive-positive_total,
        "lender_base_cents_delta": l_gross,
        "lender_bonus_cents_delta": l_bonus,
        "home_base_cents_delta": h_gross,
        "home_bonus_cents_delta": h_bonus,
        "lender_total_cents_delta": l_gross+l_bonus,
        "home_total_cents_delta": h_gross+h_bonus,
        "other_rows_total_cents_delta": -(l_gross+l_bonus+h_gross+h_bonus),
    }


def _scan(rows):
    g = sum(x for x, _ in rows.values())
    p = sum(max(0, y) for _, y in rows.values())
    counts = {j: 0 for j in (-1, 0, 1)}
    both_bonus_changes = neither_bonus_changes = negative_home = 0
    least = most = None
    for name, home in permutations(rows, 2):
        result = one_loan(rows[name], rows[home], g, p)
        counts[result["positive_net_pool_weight_delta"]] += 1
        lender_up = rows[name][1] >= 0
        home_down = rows[home][1] > 0
        both_bonus_changes += lender_up and home_down
        neither_bonus_changes += not lender_up and not home_down
        negative_home += result["home_total_cents_delta"] < 0
        triple = (result["lender_total_cents_delta"], name, home)
        least = triple if least is None else min(least, triple)
        most = triple if most is None else max(most, triple)
    example_pairs = (
        ("Darien - Darien Library", "Manchester - Manchester Public Library"),
        ("Darien - Darien Library", "Bethlehem - Bethlehem Public Library"),
        ("Bethlehem - Bethlehem Public Library", "Manchester - Manchester Public Library"),
        ("Bethlehem - Bethlehem Public Library", "Sterling - Sterling Public Library"),
    )
    return {
        "gross_lending_weight": g,
        "positive_net_weight": p,
        "ordered_distinct_row_pairs": sum(counts.values()),
        "pairs_by_positive_net_weight_change": counts,
        "pairs_with_both_net_weights_changing": both_bonus_changes,
        "pairs_with_neither_net_weight_changing": neither_bonus_changes,
        "pairs_with_negative_home_payment_delta": negative_home,
        "min_lender_payment_delta_cents_and_pair": least,
        "max_lender_payment_delta_cents_and_pair": most,
        "examples": [
            {"lender": l, "home_library": h, **one_loan(rows[l], rows[h], g, p)}
            for l, h in example_pairs
        ],
    }


def report():
    rows = load()
    return {
        "scope": "Counterfactual unrounded grants, not realized transaction flows, payouts, costs, or welfare.",
        "source": SOURCE,
        "source_projection_sha256": EXTRACT_SHA256,
        "per_pool_cents": POOL,
        "raw_gross_and_recomputed_net": _scan(weights(rows, False)),
        "one_row_reconciliation_sensitivity": _scan(weights(rows, True)),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
