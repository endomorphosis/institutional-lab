"""Independent check using decimal rounding and all eligible corner counts."""
import json
from decimal import Decimal, ROUND_HALF_UP
from itertools import product
from pathlib import Path

HERE = Path(__file__).parent


def review():
    retained = json.loads((HERE/'report.json').read_text())
    data = json.loads((HERE/'hud2019.json').read_text())
    assert retained['cohort'] == data
    assert (data['searches'], data['housing_agencies']) == (194788, 1379)
    n = data['searches']
    points = data['checkpoints']
    assigned = {}
    for i in range(n+1):
        k = int((Decimal(i)*1000/n).quantize(Decimal(1), rounding=ROUND_HALF_UP))
        if k in (319, 449, 610, 632):
            assigned.setdefault(k, []).append(i)
    expected = []
    for p in points:
        candidates = assigned[p['tenths_percent']]
        if 'completed_count' in p:
            assert p['completed_count'] in candidates
            candidates = [p['completed_count']]
        expected.append([p['day'], min(candidates), max(candidates)])
    assert expected == retained['cumulative_count_bounds']
    windows = [set(range(a+1, b+1)) for a, b in zip(
        [-1]+[r[0] for r in expected[:-1]], [r[0] for r in expected], strict=True)]
    lo_hi = {k: tuple(x['overlap'] for x in (r['lower'], r['upper']))
             for k, r in retained['results'].items()}
    assert lo_hi == {
        'days_61_90': (25129, 25517), 'days_70_99': (0, 56814),
        'days_91_120': (0, 31491), 'days_181_210': (0, 4349),
        'days_61_90_and_181_210': (25129, 29866),
    }
    for case in retained['results'].values():
        shut = {d for a, b in case['closures'] for d in range(a, b+1)}
        low, high = [], []
        for corner in product(*({lo, hi} for _, lo, hi in expected)):
            bins = [b-a for a, b in zip((0,)+corner[:-1], corner, strict=True)]
            low.append(sum(x for x, w in zip(bins, windows, strict=True) if w <= shut))
            high.append(sum(x for x, w in zip(bins, windows, strict=True) if w & shut))
        assert case['lower']['overlap'] == min(low)
        assert case['upper']['overlap'] == max(high)
        for key in ('lower', 'upper'):
            witness = case[key]
            counts = witness['day_counts']
            assert counts == sorted(counts) and len({d for d, _ in counts}) == len(counts)
            assert all(0 <= d <= 240 and 0 < k <= n for d, k in counts)
            cumulative = [sum(k for d, k in counts if d <= end) for end, _, _ in expected]
            assert cumulative == witness['completed']
            assert all(lo <= count <= hi for (_, lo, hi), count in zip(expected, cumulative, strict=True))
            assert witness['not_completed_by_horizon']+cumulative[-1] == n
            assert sum(k for d, k in counts if d in shut) == witness['overlap']
            # Both middle order statistics at 60 where relevant; also true
            # for the odd-size lower/upper samples without interpolating.
            assert sum(k for d, k in counts if d < 60) < (cumulative[-1]+1)//2
            assert cumulative[0] > cumulative[-1]//2
    print('Five sharp voucher calendar envelopes and ten integer witness schedules verified')


if __name__ == '__main__':
    review()
