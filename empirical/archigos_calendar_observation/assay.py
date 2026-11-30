"""Replay calendar snapshots against the pinned Archigos effective-leader archive."""
import argparse
from bisect import bisect_left, bisect_right
from calendar import monthrange
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from hashlib import sha256
import json
from pathlib import Path
import warnings

from empirical.archigos_spell_clocks.assay import EXITS, RELEASE_END, SHA, SOURCE

START, STOP = date(1980, 1, 1), date(2010, 1, 1)
CALENDARS = ("month_start", "month_middle", "month_end", "quarter_start")
EVENT_CODES = tuple(sorted(EXITS - {"Still in Office"}))


@dataclass(frozen=True)
class Spell:
    key: str
    state: int
    person: str
    start: date
    end: date
    code: str


def read_records(path):
    import pandas as pd  # Needed only for regeneration.
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("unexpected Archigos release or bytes")
    cols = ["obsid", "ccode", "leadid", "startdate", "enddate", "exit"]
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", category=UnicodeWarning, module="pandas")
        frame = pd.read_stata(path, columns=cols, convert_dates=False)
    return [Spell(key, int(state), person, date.fromisoformat(start), date.fromisoformat(end), code)
            for key, state, person, start, end, code in frame[cols].itertuples(index=False, name=None)]


def calendars(start=START, stop=STOP):
    schedule = {key: {start, stop} for key in CALENDARS}
    for year in range(start.year, stop.year + 1):
        for month in range(1, 13):
            first = date(year, month, 1)
            dates = (first, date(year, month, 15), date(year, month, monthrange(year, month)[1]),
                     first if month in (1, 4, 7, 10) else None)
            for key, tick in zip(CALENDARS, dates, strict=True):
                if tick is not None and start < tick < stop:
                    schedule[key].add(tick)
    return {key: sorted(ticks) for key, ticks in schedule.items()}


def state_series(records):
    states, seen = defaultdict(list), set()
    for row in records:
        if (not row.key or row.key in seen or row.state <= 0 or not row.person
                or not row.start <= row.end <= RELEASE_END or row.code not in EXITS):
            raise ValueError("invalid or duplicate archive spell")
        seen.add(row.key)
        states[row.state].append(row)
    for rows in states.values():
        rows.sort(key=lambda r: (r.start, r.end, r.key))
        if any(a.end > b.start or a.code == "Still in Office" for a, b in zip(rows, rows[1:])):
            raise ValueError("overlap or nonterminal ongoing record")
    return states


def replay(rows, ticks, *, after, refinement=None, on_covered=None):
    """Both endpoints must be observed in one continuous, date-resolution coverage block.

    Optional callback receives (left date, endpoint change, number of archive ends)
    once per eligible interval.
    """
    if len(ticks) < 2 or any(a >= b for a, b in zip(ticks, ticks[1:])):
        raise ValueError("expected increasing distinct snapshot dates")
    positive = [r for r in rows if r.start < r.end]
    starts = [r.start for r in positive]
    block = []
    for i, row in enumerate(positive):
        block.append(block[-1] if i and positive[i-1].end == row.start else i)
    events = [r for r in rows if r.code != "Still in Office"]
    ends = [r.end for r in events]
    border = bisect_right if after else bisect_left

    def snapshot(tick):
        i = border(starts, tick) - 1
        if i < 0 or (positive[i].end <= tick if after else positive[i].end < tick):
            return None
        return i

    if refinement is not None and (not set(ticks).issubset(refinement)
                                   or any(a >= b for a, b in zip(refinement, refinement[1:]))):
        raise ValueError("expected a nested, increasing refinement")
    positions = [border(ends, tick) for tick in ticks]
    snapshots = [snapshot(tick) for tick in ticks]
    book = Counter()
    cause = {code: Counter() for code in EVENT_CODES}
    for i, (a, b) in enumerate(zip(snapshots, snapshots[1:])):
        ended = events[positions[i]:positions[i+1]]
        # No observed vacancy: an archive gap is unknown coverage, even if both
        # endpoints have a person. Skip these intervals before computing changes.
        if a is None or b is None or block[a] != block[b]:
            reason = "unobserved_endpoint" if a is None or b is None else "interior_gap"
            book[reason + "_intervals"] += 1
            for row in ended:
                cause[row.code][reason] += 1
            continue
        book["covered_intervals"] += 1
        changed = positive[a].person != positive[b].person
        if changed and not ended:
            raise ArithmeticError("covered endpoint change without archive end")
        if on_covered is not None:
            on_covered(ticks[i], changed, len(ended))
        book["endpoint_changes"] += changed
        if refinement is not None:
            lo = bisect_right(refinement, ticks[i])
            hi = bisect_left(refinement, ticks[i+1])
            within = [snapshot(tick) for tick in refinement[lo:hi]]
            if any(j is None or block[j] != block[a] for j in within):
                raise ArithmeticError("eligible coarse interval had uncovered refinement")
            people = [positive[j].person for j in (a, *within, b)]
            fine = sum(x != y for x, y in zip(people, people[1:]))
            if not changed <= fine <= len(ended):
                raise ArithmeticError("nested snapshot bound violated")
            book["same_coverage_monthly_changes"] += fine
            book["quarters_with_additional_monthly_changes"] += fine > changed
        book["multi_end_intervals"] += len(ended) > 1
        book["multi_end_with_change"] += len(ended) > 1 and changed
        book["return_with_intervening_person"] += (
            a != b and not changed
            and any(positive[j].person != positive[a].person for j in range(a+1, b))
        )
        for row in ended:
            name = ("singleton_change" if changed and len(ended) == 1 else
                    "compressed_change" if changed else "stable_endpoints")
            cause[row.code][name] += 1
            book["covered_zero_day_ends"] += row.start == row.end

    observed_keys = {positive[i].key for i in snapshots if i is not None}
    # A calendar's eligibility rule for short spells is fixed independently of
    # coverage in their surrounding intervals and includes zero-day spells.
    for row in rows:
        if ticks[0] < row.start <= row.end < ticks[-1] and (row.end-row.start).days <= 30:
            book["short_spells"] += 1
            book["short_spells_seen"] += row.key in observed_keys
    return book, cause


def build(records):
    states = state_series(records)
    result = {}
    schedules = calendars()
    for calendar, ticks in schedules.items():
        sides = {}
        for label, after in (("after", True), ("before", False)):
            counts = Counter()
            causes = {c: Counter() for c in EVENT_CODES}
            for rows in states.values():
                refinement = schedules["month_start"] if calendar == "quarter_start" else None
                book, cause = replay(rows, ticks, after=after, refinement=refinement)
                counts.update(book)
                for code, bins in cause.items():
                    causes[code].update(bins)
            cols = ("singleton_change", "compressed_change", "stable_endpoints",
                    "unobserved_endpoint", "interior_gap")
            by_cause = {c: {k: causes[c][k] for k in cols} for c in EVENT_CODES}
            totals = {k: sum(row[k] for row in by_cause.values()) for k in cols}
            covered = sum(totals[k] for k in cols[:3])
            changes = counts["endpoint_changes"]
            if (changes != totals["singleton_change"] + counts["multi_end_with_change"]
                    or changes > covered or sum(totals.values()) != sum(
                        row.code != "Still in Office" and
                        (START < row.end <= STOP if after else START <= row.end < STOP)
                        for rows in states.values() for row in rows)):
                raise ArithmeticError("inconsistent endpoint accounting")
            sides[label] = dict(counts, causes=by_cause, end_totals=totals,
                                covered_archive_ends=covered,
                                covered_count_shortfall=covered-changes,
                                covered_ends_without_singleton_match=covered-totals["singleton_change"])
        result[calendar] = dict(snapshot_dates=len(ticks), panels=sides)
    return dict(schema="institutional-lab/archigos-calendar-observation/v1", source_url=SOURCE,
                source_sha256=SHA, source_spells=sum(map(len, states.values())),
                source_state_codes=len(states), first_snapshot=START.isoformat(),
                last_snapshot=STOP.isoformat(), calendars=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    print(json.dumps(build(read_records(args.source)), indent=2, sort_keys=True))
