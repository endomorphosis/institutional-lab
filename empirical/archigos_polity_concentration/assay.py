"""Exact state-code sensitivity for frozen Archigos holdout forecasts."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import accumulate
import argparse
import json
from pathlib import Path

from empirical.archigos_spell_clocks import assay as arch

PRIOR = Path(arch.__file__).with_name("report.json")
PRIOR_SHA = "57ea84a977c1eef3f96fcda001320be2f727e92c8aff87eb04bb5d1c82bde526"


def summarize(blocks, *, equal):
    """Blocks are (score sum, spell count); freeze all forecasts when deleting."""
    if len(blocks) < 2 or any(n <= 0 for _, n in blocks):
        raise ValueError("need at least two nonempty blocks")
    pairs = [(F(s)/n, 1) if equal else (F(s), n) for s, n in blocks]
    mass = sum(s for s, _ in pairs)
    total = sum(n for _, n in pairs)
    leave_one = [(mass-s)/(total-n) for s, n in pairs]
    positive = sorted((s for s, _ in pairs if s > 0), reverse=True)
    lose = 0 if mass <= 0 else next((k for k, lost in enumerate(accumulate(positive), 1)
                                    if k < len(pairs) and lost >= mass), None)
    return dict(brier_gap=mass/total, positive_blocks=len(positive),
                zero_blocks=sum(s == 0 for s, _ in pairs),
                negative_blocks=sum(s < 0 for s, _ in pairs),
                leave_one_bounds=[min(leave_one), max(leave_one)],
                first_k_allowing_nonpositive=lose)


def study(records, prior):
    frame = [(code, start, end, group, kind) for _, code, start, end, group, kind in records
             if arch.WINDOWS["held_out"][0] <= start.year <= arch.WINDOWS["held_out"][1]
             and group in arch.STRATA]
    results = []
    for f in prior["fixed_forecast_scores"]:
        years, endpoint = f["years"], f["endpoint"]
        pooled = F(f["train_pooled"])
        fit = {g: F(p) for g, p in f["train_by_entry"].items()}
        by_state = defaultdict(Counter)
        for code, start, end, group, kind in frame:
            y = arch.outcome(start, end, kind, years, arch.ENDPOINTS[endpoint])
            if y is None:
                raise ValueError("held-out outcome unexpectedly unresolved")
            by_state[code][group, y] += 1
        blocks = []
        for c in by_state.values():
            n = sum(c.values())
            s = sum(k*((pooled-y)**2-(fit[g]-y)**2) for (g, y), k in c.items())
            blocks.append((s, n))
        spell, state = (summarize(blocks, equal=equal) for equal in (False, True))
        pinned = f["held_out"]
        if (len(frame) != pinned["n"]
                or [spell["brier_gap"]]*2 != [F(x) for x in pinned["brier_gap_pooled_minus_entry"]]):
            raise ArithmeticError("frozen cohort or paired score changed")
        results.append(dict(years=years, endpoint=endpoint, spells=len(frame), state_codes=len(blocks),
                            states_with_both_entry_classes=sum(
                                {g for g, _ in c} == set(arch.STRATA) for c in by_state.values()),
                            min_max_spells_per_state=[min(n for _, n in blocks), max(n for _, n in blocks)],
                            spell_weighted=spell, state_equal=state))
    return dict(schema="institutional-lab/archigos-polity-concentration/v1",
                prior_report_sha256=PRIOR_SHA, source_sha256=arch.SHA, results=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    raw = PRIOR.read_bytes()
    if sha256(raw).hexdigest() != PRIOR_SHA:
        raise ValueError("prior benchmark mismatch")
    print(json.dumps(study(arch.read_records(args.source), json.loads(raw)),
                     sort_keys=True, indent=2, default=str))
