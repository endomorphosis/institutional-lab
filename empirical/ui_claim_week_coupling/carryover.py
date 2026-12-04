"""Replay observed arrivals through illustrative weekly processing queues."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from .freeze import STATES, YEARS, render
from .replay import OBS, build

DONOR_SHA256 = "60754d089914c5e2df21f94b2b26ba67869fb5cc3407c0ea315c4068b6014ccb"
TOTAL_CAP = 60_000


def queue(arrivals, cap):
    """Same-week service, empty initial queue and no carryover of idle slots."""
    if type(cap) is not int or cap < 0:
        raise ValueError("capacity must be a nonnegative integer")
    end = []
    pending = 0
    for new in arrivals:
        if type(new) is not int or new < 0:
            raise ValueError("arrivals must be nonnegative integers")
        pending = max(0, pending + new - cap)
        end.append(pending)
    return end


def _terminal_floor(arrivals, dates):
    """Smallest constant integer cap that empties this queue in the last week."""
    running = 0
    suffixes = []
    for length, count in enumerate(reversed(arrivals), start=1):
        running += count
        suffixes.append((Fraction(running, length), length, running))
    mean, length, total = max(suffixes)
    cap = -(-mean.numerator // mean.denominator)
    if queue(arrivals, cap)[-1] or (cap and not queue(arrivals, cap - 1)[-1]):
        raise ArithmeticError("terminal capacity and witness do not reconcile")
    return {
        "slots_per_week": cap,
        "binding_suffix_start": dates[-length],
        "binding_suffix_weeks": length,
        "binding_suffix_total_arrivals": total,
        "binding_suffix_mean": str(mean),
    }


def _summary(dates, backlog):
    peak = max(backlog)
    return {
        "peak": peak,
        "positive_peak_weeks": [d for d, b in zip(dates, backlog, strict=True) if b == peak and peak > 0],
        "sum_end_week_backlogs": sum(backlog),
        "weeks_with_backlog": sum(b > 0 for b in backlog),
        "episode_starts": [d for i, (d, b) in enumerate(zip(dates, backlog, strict=True))
                           if b and (not i or not backlog[i - 1])],
        "episode_clears": [d for i, (d, b) in enumerate(zip(dates, backlog, strict=True))
                           if not b and i and backlog[i - 1]],
        "end_year": backlog[-1],
    }


def replay(source=OBS):
    raw = source.read_bytes()
    if sha256(raw).hexdigest() != DONOR_SHA256:
        raise ValueError("weekly claims projection SHA256 mismatch")
    # Reuse the donor's provenance, date-grid and count validation.
    previous = build(raw)
    rows = json.loads(raw)["rows"]
    years = {}
    for year in YEARS:
        group = [r for r in rows if r["week_ending"].startswith(str(year))]
        days = [r["week_ending"] for r in group]
        loads = {s: [r[s] for r in group] for s in STATES}
        combined = [sum(pair) for pair in zip(*(loads[s] for s in STATES), strict=True)]
        same_week_only = [max(0, n - TOTAL_CAP) for n in combined]
        flexible = queue(combined, TOTAL_CAP)
        by_state = {s: queue(x, TOTAL_CAP // len(STATES)) for s, x in loads.items()}
        fixed = [sum(pair) for pair in zip(*(by_state[s] for s in STATES), strict=True)]
        if not all(a <= b <= c for a, b, c in zip(same_week_only, flexible, fixed, strict=True)):
            raise ArithmeticError("queue dominance violation")
        state_min = {s: _terminal_floor(x, days) for s, x in loads.items()}
        years[str(year)] = {
            "flexible": _summary(days, flexible),
            "ring_fenced_total": _summary(days, fixed),
            "ring_fenced_by_state": {s: _summary(days, chain) for s, chain in by_state.items()},
            "minimum_constant_cap_to_end_empty": {
                "flexible": _terminal_floor(combined, days),
                "ring_fenced_states": state_min,
                "ring_fenced_total_slots": sum(r["slots_per_week"] for r in state_min.values()),
            },
            "weekly": [{"week_ending": d, "fresh_arrival_excess": new,
                        "flexible_end_backlog": flex, "ring_fenced_end_backlog": ring}
                       for d, new, flex, ring in zip(days, same_week_only, flexible, fixed, strict=True)],
        }
    return {
        "schema": "institutional-lab/eta-539-carryover/v1",
        "projection_sha256": DONOR_SHA256,
        "raw_source_sha256": previous["source_sha256"],
        "total_slots_per_week": TOTAL_CAP,
        "ring_fenced_slots_per_state_per_week": TOTAL_CAP // len(STATES),
        "years": years,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new report path (never overwritten)")
    if (output := parser.parse_args().output) is None:
        print(render(replay()), end="")
    else:
        with output.open("x") as handle:
            handle.write(render(replay()))


if __name__ == "__main__":
    main()
