"""Exact overlap envelopes from grouped voucher lease-up timing."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLOSURES = {
    'days_61_90': ((61, 90),),
    'days_70_99': ((70, 99),),
    'days_91_120': ((91, 120),),
    'days_181_210': ((181, 210),),
    'days_61_90_and_181_210': ((61, 90), (181, 210)),
}


def count_intervals(total, checkpoints):
    """Invert round-half-up display to a tenth of one percentage point."""
    if type(total) is not int or total <= 0 or not checkpoints:
        raise ValueError('Need a positive integer denominator and ordered checkpoints')
    previous_day, previous_max = -1, 0
    bounds = []
    for point in checkpoints:
        day, p = point['day'], point['tenths_percent']
        if type(day) is not int or day <= previous_day or type(p) is not int or not 0 <= p <= 1000:
            raise ValueError('Invalid day or rounded percentage')
        lo = max(0, (total*(2*p-1)+1999)//2000)
        hi = min(total, (total*(2*p+1)-1)//2000)
        if 'completed_count' in point:
            count = point['completed_count']
            if type(count) is not int or not lo <= count <= hi:
                raise ValueError('Published count inconsistent with rounded rate')
            lo = hi = count
        if lo > hi or lo < previous_max:
            raise ValueError('This solver needs nonoverlapping ordered cumulative count intervals')
        bounds.append((day, lo, hi))
        previous_day, previous_max = day, hi
    return tuple(bounds)


def envelope(total, bounds, closures):
    """Sharp extrema and witness schedules under stipulated within-bin freedom."""
    if type(total) is not int or total <= 0 or not bounds:
        raise ValueError('Need denominator and count bounds')
    last_day, last_upper = -1, 0
    for day, lo, hi in bounds:
        if (any(type(x) is not int for x in (day, lo, hi)) or day <= last_day
                or not last_upper <= lo <= hi <= total):
            raise ValueError('Invalid ordered cumulative bounds')
        last_day, last_upper = day, hi
    horizon = last_day
    shut = set()
    for a, b in closures:
        if type(a) is not int or type(b) is not int or not 0 <= a <= b <= horizon:
            raise ValueError('Closure must be inside the observed day horizon')
        shut.update(range(a, b+1))
    previous = -1
    bins = []
    for day, _, _ in bounds:
        support = range(previous+1, day+1)
        bins.append((tuple(d for d in support if d in shut), tuple(d for d in support if d not in shut)))
        previous = day

    def extreme(maximize):
        # A mixed bin can place all its completions off/on the closure. Once
        # membership is fixed, rewrite the loss in terms of cumulative counts.
        flags = [int(bool(inside) if maximize else not outside) for inside, outside in bins]
        endpoints = []
        for (_, lo, hi), here, following in zip(bounds, flags, flags[1:]+[0], strict=True):
            coef = here-following
            use_high = coef > 0 if maximize else coef < 0
            endpoints.append(hi if use_high else lo)
        schedule = []
        last = 0
        for i, (inside, outside) in enumerate(bins):
            n = endpoints[i]-last
            last += n
            if n:
                # Latest early-bin day is used in these witnesses, preserving
                # the separately reported median of 60 for these calendars.
                day = (inside if flags[i] else outside)[-1]
                schedule.append([day, n])
        lost = sum(n for d, n in schedule if d in shut)
        return dict(overlap=lost, day_counts=schedule, completed=endpoints,
                    not_completed_by_horizon=total-last)

    return dict(lower=extreme(False), upper=extreme(True))


def report():
    data = json.loads((HERE/'hud2019.json').read_text())
    n = data['searches']
    bounds = count_intervals(n, data['checkpoints'])
    results = {label: dict(closures=[list(c) for c in calendar], **envelope(n, bounds, calendar))
               for label, calendar in CLOSURES.items()}
    return dict(schema='institutional-lab/hud-voucher-calendar-overlap/v1',
                cohort=data, rounding='nearest tenth percentage point, lower half-tie included',
                scope='descriptive overlap for a fixed cohort-relative calendar; no rescheduling or causal effect',
                cumulative_count_bounds=[list(b) for b in bounds], results=results)


if __name__ == '__main__':
    print(json.dumps(report(), sort_keys=True, indent=2))
