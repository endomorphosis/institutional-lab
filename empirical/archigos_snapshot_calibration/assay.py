"""Chronologically held-out calibration of sparse Archigos turnover counts."""
import argparse
from collections import Counter, defaultdict
from datetime import date
from fractions import Fraction
import json
from pathlib import Path

from empirical.archigos_calendar_observation.assay import calendars, read_records, replay, state_series
from empirical.archigos_spell_clocks.assay import SHA, SOURCE

TRAIN = (date(1950, 1, 1), date(1980, 1, 1))
HOLDOUT = (TRAIN[1], date(2010, 1, 1))


def cells(states, window, *, after):
    """Histogram of missed ends by state, anchor year and observed endpoint change."""
    ticks = calendars(*window)["quarter_start"]
    result = defaultdict(Counter)
    for state, rows in states.items():
        def record(left, changed, n):
            result[state, left.year, changed][n-int(changed)] += 1
        replay(rows, ticks, after=after, on_covered=record)
    return result


def merge(cell_items):
    total = (Counter(), Counter())
    for (_state, _year, changed), hist in cell_items:
        total[int(changed)].update(hist)
    return total


def moments(hist):
    return sum(hist.values()), sum(k*v for k, v in hist.items()), sum(k*k*v for k, v in hist.items())


def fit(train):
    ns, sums, _ = zip(*(moments(hist) for hist in train), strict=True)
    if not all(ns):
        raise ValueError("both endpoint classes must occur in training")
    p = Fraction(sum(sums), sum(ns))
    return dict(raw_count=(Fraction(0), Fraction(0)), pooled_add_on=(p, p),
                endpoint_add_on=tuple(Fraction(s, n) for n, s in zip(ns, sums, strict=True)))


def score(histograms, add_on):
    bias = mse = Fraction(0)
    windows = changes = missed = 0
    for change, (hist, pred) in enumerate(zip(histograms, add_on, strict=True)):
        n, lost, square = moments(hist)
        windows += n
        changes += n*change
        missed += lost
        bias += n*pred-lost
        # Difference of squared losses from raw count is exactly determined by
        # the first moment in each observable cell and its frozen add-on.
        mse += square - 2*pred*lost + n*pred*pred
    return dict(windows=windows, raw_count=changes, archive_ends=changes+missed,
                prediction_total=changes+missed+bias, signed_count_error=bias,
                interval_mse=mse/windows if windows else None)


def evaluate(panels, forecasts):
    pooled = merge(panels.items())
    grouped = defaultdict(list)
    for key, hist in panels.items():
        grouped[key[0]].append((key, hist))
    by_state = [merge(items) for items in grouped.values()]
    result = {"state_codes": len(by_state)}
    for label, add_on in forecasts.items():
        scores = score(pooled, add_on)
        block_errors = [score(hist, add_on)["signed_count_error"] for hist in by_state]
        scores.update(sum_absolute_state_count_error=sum(map(abs, block_errors)),
                      states_overpredicting=sum(e > 0 for e in block_errors),
                      states_underpredicting=sum(e < 0 for e in block_errors))
        result[label] = scores
    return result


def build(records):
    states = state_series(records)
    panels = {}
    for label, after in (("after", True), ("before", False)):
        training = cells(states, TRAIN, after=after)
        forecasts = fit(merge(training.items()))
        holdout = cells(states, HOLDOUT, after=after)
        train_states = {s for s, _year, _changed in training}
        panels[label] = dict(
            frozen_add_on_by_same_different_endpoints=forecasts,
            training=evaluate(training, forecasts),
            holdout=evaluate(holdout, forecasts),
            holdout_by_decade={str(y): evaluate({k: v for k, v in holdout.items() if y <= k[1] < y+10},
                                                forecasts) for y in (1980, 1990, 2000)},
            holdout_by_training_coverage={
                "states_seen_in_training": evaluate({k: v for k, v in holdout.items()
                                                     if k[0] in train_states}, forecasts),
                "states_not_seen_in_training": evaluate({k: v for k, v in holdout.items()
                                                         if k[0] not in train_states}, forecasts)})
    return dict(schema="institutional-lab/archigos-snapshot-calibration/v1", source_url=SOURCE,
                source_sha256=SHA, train_anchors=tuple(map(str, TRAIN)),
                holdout_anchors=tuple(map(str, HOLDOUT)), panels=panels)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    print(json.dumps(build(read_records(args.source)), indent=2, sort_keys=True, default=str))
