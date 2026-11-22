"""Check benchmark bounds by a separate exact left-pair/right-tail enumeration."""
import json
from pathlib import Path

ROOT = Path(__file__).parent


def direct(bounds, closed, limit):
    supports = tuple(set(range(start, end+1)) for start, (end, _, _) in zip(
        [0]+[v[0]+1 for v in bounds[:-1]], bounds, strict=True))
    yes = [len(s & closed)*limit for s in supports]
    no = [len(s-closed)*limit for s in supports]
    options = [range(lo, hi+1) for _, lo, hi in bounds]
    assert len(options[2]) == 1
    fixed = options[2].start
    # Given exact day 180, date 240 is independent of days 60 and 90.
    tail = [c-fixed for c in options[3] if 0 <= c-fixed <= yes[3]+no[3]]
    if not tail:
        return None
    lower, upper = [], []
    for a in options[0]:
        if not 0 <= a <= yes[0]+no[0]:
            continue
        for b in options[1]:
            values = [a, b-a, fixed-b]
            if any(not 0 <= x <= y+z for x, y, z in zip(values, yes[:3], no[:3], strict=True)):
                continue
            lower.append(sum(max(0, x-z) for x, z in zip(values, no[:3], strict=True)))
            upper.append(sum(min(x, y) for x, y in zip(values, yes[:3], strict=True)))
    if not lower:
        return None
    return (min(lower)+max(0, min(tail)-no[3]), max(upper)+min(max(tail), yes[3]))


def review():
    src = json.loads((ROOT/'report.json').read_text())
    res = json.loads((ROOT/'throughput_report.json').read_text())
    bounds = src['cumulative_count_bounds']
    assert bounds == res['count_bounds']
    n = src['cohort']['searches']
    assert n == res['sample_size'] == 194788
    assert 61*1017 < bounds[0][1] <= 61*1018
    assert res['minimum_feasible_uniform_daily_cap'] == 1018
    assert res['split_window_cutoffs'] == dict(first_zero_lower=2793, first_uncapped_upper=3478)
    for cap, lower, upper in ((2792, 1, 50645), (2793, 0, 50654), (3477, 0, 56810), (3478, 0, 56814)):
        assert direct(bounds, set(range(70, 100)), cap) == (lower, upper)
    for scenario in res['scenarios']:
        cap = scenario['daily_cap']
        assert scenario['feasible'] == (cap >= 1018)
        for key, case in scenario['cases'].items():
            shut = {d for a, b in src['results'][key]['closures'] for d in range(a, b+1)}
            expected = direct(bounds, shut, cap)
            if case is None:
                assert expected is None
                continue
            assert (case['lower']['overlap'], case['upper']['overlap']) == expected
            for x in case.values():
                by_day = [0]*241
                begin = 0
                for (end, lo, hi), (out, inside), cum in zip(
                        bounds, x['by_bin_open_shut'], x['completed'], strict=True):
                    for is_shut, count in enumerate((out, inside)):
                        assert count >= 0
                        for t in range(end, begin-1, -1):
                            if (t in shut) == bool(is_shut):
                                by_day[t] = min(count, cap)
                                count -= by_day[t]
                        assert count == 0
                    assert sum(by_day[:end+1]) == cum and lo <= cum <= hi
                    begin = end+1
                assert sum(by_day)+x['not_completed_by_horizon'] == n
                assert sum(by_day[t] for t in shut) == x['overlap']
                assert sum(by_day[:60]) < (sum(by_day)+1)//2 <= sum(by_day[:61])
                assert sum(by_day[:61]) > sum(by_day)//2
    print('30 capped calendar cells and four cutoff neighbors independently checked')


if __name__ == '__main__':
    review()
