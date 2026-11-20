# Independent check using direct enumeration, not interval or ceiling arithmetic.
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from empirical.succession import deposition as d

cases = 0
for n, pct in product(range(1, 161), range(101)):
    counts = [i for i in range(n + 1) if abs(100 * i - pct * n) * 2 <= n]
    cases += 1
    if counts:
        assert d.compatible_counts(n, pct) == (min(counts), max(counts))
    else:
        try:
            d.compatible_counts(n, pct)
        except ValueError:
            pass
        else:
            raise AssertionError("empty compatibility set")
groups = {}
for label, n, pct in zip(d.ORDERS, (451, 386, 124), (16, 49, 57)):
    groups[label] = [F(i, n) for i in range(n + 1) if abs(100 * i - pct * n) * 2 <= n]
for label in d.ORDERS[1:]:
    diffs = [b - a for a, b in product(groups[d.ORDERS[0]], groups[label])]
    assert (min(diffs), max(diffs)) == d.evaluate()["alternative_minus_primogeniture_share_bounds"]["authors"][label]

obs = [(t, end) for t, end in product(range(1, 4), d.RecordedEnd)]
horizon_cases = 0
for sample in product(obs, repeat=3):
    options = [[(t, end)] if end != d.RecordedEnd.RIGHT_CENSORED else
               [(t+dt, outcome) for dt, outcome in
                product(range(1,5), (d.RecordedEnd.NON_DEPOSITION, d.RecordedEnd.DEPOSITION))]
               for t, end in sample]
    completed = list(product(*options))
    def rate(events, h):
        return F(sum(end == d.RecordedEnd.DEPOSITION and t <= h for t, end in events), 3)
    for h in range(1,5):
        actual = [rate(c, h) for c in completed]
        final = [rate(c, 7) for c in completed]
        expected = d.describe_candidate([d.Reign(t, e) for t,e in sample], horizon=h)
        assert expected["horizon_deposition_completion_bounds"] == (min(actual), max(actual))
        assert expected["eventual_deposition_completion_bounds"] == (min(final), max(final))
        horizon_cases += 1
print(json.dumps({"rounding_design_cells_checked":cases, "horizon_configs_checked":horizon_cases,
                  "historical_authors_contrast_product_enumeration": "pass"}))
