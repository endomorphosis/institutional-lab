"""Cross the definition used to fit and apply the five-year Archigos return split."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

from empirical.archigos_competing_risks import assay as risks
from empirical.archigos_return_clock import assay as prior
from empirical.archigos_spell_clocks import assay as clock

DEFINITIONS = ("dated", "counter")
CROSSES = tuple(product(DEFINITIONS, repeat=2))
KEYS = tuple(f"{a}_fit__{b}_route" for a, b in CROSSES)


def decomposition(dd, dc, cd, cc):
    """Symmetrize the two possible orders of changing fit and routing."""
    return {
        **dict(zip(KEYS, (dd, dc, cd, cc), strict=True)),
        "counter_minus_dated": cc - dd,
        "fit_component": (cd - dd + cc - dc) * F(1, 2),
        "routing_component": (dc - dd + cc - cd) * F(1, 2),
        "interaction": cc - cd - dc + dd,
    }


def support(spell):
    return risks.admissible(spell.start, spell.end, spell.exit, 5)


def status(spell, history):
    return bool(history[spell.obs]), bool(spell.previous)


def fit(training, history):
    base = defaultdict(Counter)
    split = defaultdict(Counter)
    for s in training:
        labels = support(s)
        base[s.entry][labels] += 1
        for definition, flag in zip(DEFINITIONS, status(s, history), strict=True):
            split[definition, s.entry, flag][labels] += 1
    return ({k: risks.probabilities(c) for k, c in base.items()},
            {k: risks.probabilities(c) for k, c in split.items()})


def bounds(candidates):
    lows, highs = defaultdict(F), defaultdict(F)
    n = unresolved = 0
    for items in candidates:
        if not items:
            raise ValueError("missing admissible outcomes")
        for k in items[0]:
            vals = [v[k] for v in items]
            lows[k] += min(vals)
            highs[k] += max(vals)
        n += 1
        unresolved += len(items) > 1
    if not n:
        raise ValueError("empty evaluation cohort")
    return {"n": n, "unresolved": unresolved,
            "bounds": {k: [lows[k] / n, highs[k] / n] for k in lows}}


def evaluate(spells, history, base, split):
    for s in spells:
        flags = dict(zip(DEFINITIONS, status(s, history), strict=True))
        reference = base[s.entry]
        laws = [split.get((fit_key, s.entry, flags[route_key]), reference)
                for fit_key, route_key in CROSSES]
        yield [decomposition(*(sum(risks.onehot_gap(reference, law, label).values())
                               for law in laws)) for label in support(s)]


def report(records):
    records = list(records)
    history = prior.history(records)
    windows = {k: [s for s in records if lo <= s.start.year <= hi and s.entry in clock.STRATA]
               for k, (lo, hi) in clock.WINDOWS.items()}
    base, split = fit(windows["training"], history)
    return {
        "schema": "institutional-lab/archigos-return-routing/v1",
        "source_url": clock.SOURCE, "source_sha256": clock.SHA,
        "horizon_calendar_years": 5, "start_windows": clock.WINDOWS,
        "score": "entry-only minus split, five-coordinate Brier; larger favors the split",
        "scope": "retrospective forecast attribution, not causal or a simulator default",
        "definition_changes": {
            name: sum(a != b for a, b in (status(s, history) for s in rows))
            for name, rows in windows.items()
        },
        "n_training": len(windows["training"]),
        "evaluation": {k: bounds(evaluate(windows[k], history, base, split))
                       for k in ("held_out", "right_edge")},
    }


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    print(json.dumps(report(prior.read_records(p.parse_args().source)), indent=2,
                     sort_keys=True, default=str))


if __name__ == "__main__":
    main()
