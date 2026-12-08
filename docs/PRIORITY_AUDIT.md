# The same observed exits can hide opposite incentives

A test of competition as a check on extraction needs to distinguish realized
departures from those that would follow extraction in windows where the
ruler restrained. We reuse the [two-priority warning model](EXIT_PRIORITY_SIGNAL.md)
and define a 32-window synthetic panel that matches its selected-action
record. No society worlds, new data, or default calibrations are used.

On four low warnings the ruler extracts, one resident leaves each time,
and the source loses 2 per move. On 28 high warnings the ruler restrains;
there are no observed departures. The upfront gain from extraction is 5,
and under forced extraction each window's loss would be 2 or 10 depending
on its latent priority. The action and warning timestamps are observed in
the fixture; priority during restraint is not. All completions yield the
same selected exit rate 1/8, mean loss among observed exits 2, and net gain
of 3/8 per window under the observed rule.

Let `m` be the number of low-loss priority draws among the 28 restraint
windows. Holding priority and capacity fixed if the ruler changes action,
the mean net gain from extracting in all 32 windows is
`(8m - 128) / 32`.
Requiring strict optimality of the observed high-warning restraint
means that its total hypothetical extraction gain `8m - 140` is
negative. With integer windows this leaves `m ≤ 17`, the same cutoff
as weak optimality because equality would require `m = 17.5`.
Optimality is not observed. It excludes some completions but does not
identify the sign of the forced-policy payoff.

| Compatible completion | Low-loss priorities among restraint windows | Forced extraction gain per window | Observed policy strictly optimal? |
|---|---:|---:|---|
| Archived equal-prior control | 12 | −1 | Yes |
| Break-even | 16 | 0 | Yes |
| Positive forced gain | 17 | +1/4 | Yes |

At `m = 17`, extracting on high warnings alone would lose 4 net across
the 28 windows, yet always extracting would still net 8 across all 32.
This is not a contradiction: the selective rule gains 12 by extracting
only on the four low warnings and remains strictly preferable. Without
optimality the sharp forced-gain range is [−4, +3]; with it the range is
[−4, +1/4], with gaps of 1/4 between attainable values in this fixture.

## What verifying restraint windows would buy

Verifying `L` low and `H` high priorities in a subset of the restraint
windows places `m` in `[L, 28 - H]` before the optional optimality restriction.
Every integer in the interval is feasible by assigning the remaining
labels; no random-sampling assumption is made. The exact report preserves
all 1,305 audit-by-assumption rows and every inconsistent outcome. In
a favorable audit history, 13 high labels suffice to certify negative
gain or 17 low labels to certify positive gain. An exact tie requires
all 28 labels. Even with strict optimality, 16 verified low and 11 high
leave a tie or positive gain depending on the last label. All 28 are
needed to guarantee the exact sign in the worst case, not necessarily
in a given audit. These are deterministic conclusions for a fixed panel,
not statistical power or field sample-size recommendations.

**Calibration boundary.** Matching observed exits, including loss per exit,
cannot identify this counterfactual. This example motivates logging
pre-action warnings and measuring the priority that would actually govern
admission in sampled restraint windows. A proxy for willingness or a
different queue is not such a measurement. The assumption that forcing
extraction would not change priorities, capacity, or residents' responses
beyond the defined departure is not verified by real data. There is no
regime ranking or empirical claim. Lean checks the sharp count interval,
integer optimality cutoff and worst-case tie ambiguity; Python checks the
finite report with a separate literal enumeration.

```sh
python3 -m validation.priority_audit.report | diff -u validation/priority_audit/report.json -
python3 validation/priority_audit/independent.py | diff -u validation/priority_audit/INDEPENDENT.txt -
python3 -m unittest discover -s empirical/tests -p test_priority_audit.py -v
bash lean/check.sh
```
