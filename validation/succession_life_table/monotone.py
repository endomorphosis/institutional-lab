"""Add nondecreasing annual mortality beyond age 50 as a shape assumption."""

from decimal import Decimal, localcontext
from fractions import Fraction
import json
from math import prod

from .benchmark import AGES, SURVIVORS
from .timing import ADDITIONAL, ADDITIONAL_AGES


def evaluate_stratum(anchors):
    grid = tuple(range(50, 91, 5))
    if any(anchors.get(a, 0) <= 0 for a in grid):
        raise ValueError("positive survivor counts required at every age 50–90 anchor")
    ratios = {a: Fraction(anchors[a + 5], anchors[a]) for a in grid[:-1]}
    values = list(ratios.values())
    if not all(Fraction(0) < q <= 1 for q in values):
        raise ValueError("positive nonincreasing survivor counts required")
    if any(q < r for q, r in zip(values, values[1:])):
        raise ValueError("five-year anchors violate nondecreasing annual mortality")
    # Exact feasibility of the shape assumption: fifth roots preserve the
    # ordering of these exact ratios, and piecewise constant roots fit all anchors.
    c5, r5, next5 = (ratios[a] for a in (55, 60, 65))
    ties_at_two = r5 ** 5 >= c5 ** 2 * next5 ** 3
    lower_7 = (c5 - r5) * next5
    with localcontext() as ctx:
        ctx.prec = 48
        roots = {a: (Decimal(q.numerator) / Decimal(q.denominator)) ** (Decimal(1) / 5)
                 for a, q in ratios.items()}
        witness = {x: roots[x - x % 5] for x in range(50, 90)}
        # Check that the illustrative root curve reproduces anchors at numerical precision.
        for a, q in ratios.items():
            target = Decimal(q.numerator) / Decimal(q.denominator)
            assert abs(prod(witness[x] for x in range(a, a + 5)) - target) < Decimal("1e-44")
        if ties_at_two:
            # A second witness: hold the first seven annual factors flat at
            # the 55-band root, then make up the remaining 60-band mortality.
            flat = dict(witness)
            for a in (60, 61):
                flat[a] = roots[55]
            q = Decimal(r5.numerator) / Decimal(r5.denominator)
            trailing = (q / roots[55] ** 2) ** (Decimal(1) / 3)
            if r5 == c5:
                trailing = roots[55]
            if r5 ** 5 == c5 ** 2 * next5 ** 3:
                trailing = roots[65]
            for a in (62, 63, 64):
                flat[a] = trailing
            assert all(flat[x] >= flat[x + 1] for x in range(50, 89))
            assert abs(prod(flat[x] for x in range(60, 65)) - q) < Decimal("1e-44")
            assert flat[55] * flat[56] == flat[60] * flat[61]
        examples = {}
        for t in (2, 7):
            c, r = [prod(witness[x] for x in range(a, a + t)) for a in (55, 60)]
            examples[str(t)] = format(c - r, ".6f")
    return dict(two_year_equality_feasible=ties_at_two,
                seven_year_conservative_lower_bound=str(lower_7),
                piecewise_constant_example_difference=examples)


def evaluate():
    results = {}
    for period, strata in SURVIVORS.items():
        results[period] = {}
        for sex, values in strata.items():
            anchors = dict(zip(AGES, values, strict=True)) | dict(
                zip(ADDITIONAL_AGES, ADDITIONAL[period][sex], strict=True))
            results[period][sex] = evaluate_stratum(anchors)
    return dict(annual_mortality_nondecreasing_from_age=50,
                scope="age-only single vacancy; shape assumption, not observed annual hazards",
                results=results)


if __name__ == "__main__":
    print(json.dumps(evaluate(), ensure_ascii=False, indent=2, sort_keys=True))
