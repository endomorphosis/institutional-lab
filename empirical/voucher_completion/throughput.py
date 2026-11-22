"""Sensitivity of baseline overlap to a hypothetical cap on completions per elapsed day."""
import json
from .calendar import HERE, count_intervals, report as uncapped


def partitions(bounds, windows):
    horizon = bounds[-1][0]
    unavailable = set()
    for a, b in windows:
        if not 0 <= a <= b <= horizon:
            raise ValueError('Invalid interval')
        unavailable.update(range(a, b+1))
    start, days = 0, []
    for end, _, _ in bounds:
        days.append(tuple(tuple(d for d in range(start, end+1) if (d in unavailable) == closed)
                          for closed in (False, True)))
        start = end+1
    return days


def feasible(bounds, cap):
    """Propagate reachable cumulative counts; each bin admits any integer up to its cap."""
    if type(cap) is not int or cap < 0:
        raise ValueError('Need a nonnegative integer daily cap')
    last_day, low, high = -1, 0, 0
    for day, left, right in bounds:
        low = max(low, left)
        high = min(right, high+(day-last_day)*cap)
        if low > high:
            return False
        last_day = day
    return True


def smallest_cap(bounds):
    low, high = 0, bounds[-1][2]
    while low < high:
        middle = (low+high)//2
        if feasible(bounds, middle):
            high = middle
        else:
            low = middle+1
    return low


def extrema(n, bounds, windows, cap):
    """Find exact min and max overlaps and witness bin placements."""
    days = partitions(bounds, windows)
    if not feasible(bounds, cap):
        return None
    # State: cumulative count -> (overlap total, cumulative path).
    def solve(maximize):
        level = {0: (0, ())}
        for (_, left, right), (open_days, shut_days) in zip(bounds, days, strict=True):
            outside, inside = cap*len(open_days), cap*len(shut_days)
            nxt = {}
            for c in range(left, right+1):
                for previous, (value, that_path) in level.items():
                    increment = c-previous
                    if not 0 <= increment <= outside+inside:
                        continue
                    blocked = min(increment, inside) if maximize else max(0, increment-outside)
                    candidate = (value+blocked, that_path+((c, blocked),))
                    if c not in nxt or (candidate > nxt[c] if maximize else candidate < nxt[c]):
                        nxt[c] = candidate
            level = nxt
        total, path = (max if maximize else min)(level.values())
        placements, previous = [], 0
        for c, blocked in path:
            placements.append([c-previous-blocked, blocked])
            previous = c
        return dict(overlap=total, completed=[c for c, _ in path], by_bin_open_shut=placements,
                    not_completed_by_horizon=n-previous)
    return dict(lower=solve(False), upper=solve(True))


def expand(bounds, windows, cap, witness):
    """Recover a deterministic daily witness (put each allowed portion as late as possible)."""
    schedule = []
    for dates, counts in zip(partitions(bounds, windows), witness['by_bin_open_shut'], strict=True):
        for group, count in zip(dates, counts, strict=True):
            for day in reversed(group):
                allocated = min(count, cap)
                if allocated:
                    schedule.append([day, allocated])
                    count -= allocated
            if count:
                raise ArithmeticError('Witness does not fit the daily cap')
    return sorted(schedule)


def report():
    baseline = uncapped()
    data = baseline['cohort']
    total = data['searches']
    bounds = count_intervals(total, data['checkpoints'])
    floor = smallest_cap(bounds)
    caps = [floor-1, floor, 1250, 1500, 2500, total]
    assert caps == sorted(set(caps))
    rows = []
    for cap in caps:
        cases = {}
        for label, prior in baseline['results'].items():
            windows = prior['closures']
            limits = extrema(total, bounds, windows, cap)
            if limits:
                for w in limits.values():
                    witness = expand(bounds, windows, cap, w)
                    # Both central positions are day 60. All exposed days
                    # here are after 60, so this placement does not affect overlap.
                    n240 = w['completed'][-1]
                    if not (sum(k for d, k in witness if d < 60) < (n240+1)//2
                            and sum(k for d, k in witness if d <= 60) > n240//2):
                        raise ArithmeticError('Endpoint witness must preserve the reported median')
                if cap == total and any(limits[k]['overlap'] != prior[k]['overlap'] for k in limits):
                    raise ArithmeticError('Unconstrained overlap replay changed')
            cases[label] = limits
        rows.append(dict(daily_cap=cap, feasible=feasible(bounds, cap), cases=cases))
    split = baseline['results']['days_70_99']

    def first_cap(side, target):
        lo, hi = floor, total
        while lo < hi:
            mid = (lo+hi)//2
            if extrema(total, bounds, split['closures'], mid)[side]['overlap'] == target:
                hi = mid
            else:
                lo = mid+1
        return lo

    cutoffs = dict(first_zero_lower=first_cap('lower', 0),
                   first_uncapped_upper=first_cap('upper', split['upper']['overlap']))
    return dict(schema='institutional-lab/voucher-completion-throughput/v1', split_window_cutoffs=cutoffs,
                sample_size=total, count_bounds=baseline['cumulative_count_bounds'],
                minimum_feasible_uniform_daily_cap=floor,
                cap_scope='hypothetical national completions per cohort-relative elapsed day, not calendar workload',
                scenarios=rows)


if __name__ == '__main__':
    print(json.dumps(report(), sort_keys=True, indent=2))
