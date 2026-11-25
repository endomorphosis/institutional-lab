"""CMTO Phase 1 destination switch bounds from rounded arm-level rates."""
from fractions import Fraction as F
import json

SOURCE = "https://opportunityinsights.org/wp-content/uploads/2019/08/cmto_paper.pdf"
DOI = "https://doi.org/10.1257/aer.20200407"
STATES = ("high_opportunity_lease", "other_voucher_lease", "no_voucher_lease")
CONTROL_HIGH, CONTROL_ANY = 154, 868
TREATMENT_HIGH, TREATMENT_ANY = 532, 873


def marginals(high, any_lease):
    if not 0 <= high <= any_lease <= 1000:
        raise ValueError("expected nested rates per thousand")
    return high, any_lease - high, 1000 - any_lease


def bounds(a, b, total):
    if not (0 <= a <= total and 0 <= b <= total):
        raise ValueError("invalid row and column totals")
    return max(0, a + b - total), min(a, b)


def joint_witness(rows, cols, i, j, mass):
    """Construct any feasible target cell with the specified row and column sums."""
    if (not rows or not cols or min((*rows, *cols)) < 0 or sum(rows) != sum(cols)
            or not (0 <= i < len(rows) and 0 <= j < len(cols))):
        raise ValueError("invalid marginals or target cell")
    lower, upper = bounds(rows[i], cols[j], sum(rows))
    if not lower <= mass <= upper:
        raise ValueError("target cell outside sharp interval")
    left, need = list(rows), list(cols)
    table = [[0 for _ in cols] for _ in rows]

    def put(r, c, n):
        left[r] -= n
        need[c] -= n
        table[r][c] += n

    put(i, j, mass)
    # Exhaust the target row and column away from the target cell first.
    for c in range(len(cols)):
        if c != j:
            put(i, c, min(left[i], need[c]))
    for r in range(len(rows)):
        if r != i:
            put(r, j, min(left[r], need[j]))
    for r in range(len(rows)):
        for c in range(len(cols)):
            if r != i and c != j:
                put(r, c, min(left[r], need[c]))
    assert not any(left) and not any(need)
    return table


def report():
    control = marginals(CONTROL_HIGH, CONTROL_ANY)
    treatment = marginals(TREATMENT_HIGH, TREATMENT_ANY)
    lo, hi = bounds(control[1], treatment[0], 1000)
    # Figure labels report one decimal percentage digit; each printed
    # rate can differ by half a per-thousand unit, aside from estimation.
    half = F(1, 2)
    rounding_only_minimum = bounds(CONTROL_ANY - half - (CONTROL_HIGH + half),
                                   TREATMENT_HIGH - half, 1000)[0]
    return {
        "scope": "rounded plug-in counterfactual marginals, not individual transitions or confidence bounds",
        "sources": {"author_pdf": SOURCE, "article": DOI, "figure": "3A and 3B, Phase 1"},
        "states": STATES,
        "per_thousand": {
            "control": control, "treatment": treatment,
            "high_opportunity_difference": TREATMENT_HIGH - CONTROL_HIGH,
            "any_voucher_lease_difference": TREATMENT_ANY - CONTROL_ANY,
            "estimated_effect_standard_error_high": 42,
            "estimated_effect_standard_error_any": 33,
            "other_to_high_sharp_bounds": (lo, hi),
            "other_to_high_rounding_only_lower_floor": str(rounding_only_minimum),
            "no_lease_to_any_bounds": bounds(control[2], TREATMENT_ANY, 1000),
            "any_to_no_lease_bounds": bounds(CONTROL_ANY, treatment[2], 1000),
            "other_to_high_lower_witness": joint_witness(control, treatment, 1, 0, lo),
            "other_to_high_upper_witness": joint_witness(control, treatment, 1, 0, hi),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
