# A higher punishment rate among remaining cases can mean lower exposure

[Table I of Duflo, Greenstone, Pande and Ryan (2018), p. 2131](https://bpb-us-w2.wpmucdn.com/campuspress.yale.edu/dist/7/2986/files/2019/06/Econometrica-2018_Value-of-Regulatory-Discretion_Duflo-Greenstone-Ryan-Pande.pdf#page=9)
tracks coded sequences of exchanges between Gujarat's environmental
regulator and plants. This benchmark uses the published descriptive
round counts, separate from the [randomized-inspections benchmark](REGULATORY_DISCRETION_BENCHMARK.md)
for Tables II and III. A chain can carry more than one regulatory action,
and a plant can have more than one chain.

| Regulator round | Chains still at risk | Compatible punishment actions | Share among chains still at risk | Share of the 7,423 starting chains |
|---|---:|---:|---:|---:|
| 3 | 7,423 | 160–167 | 2.16–2.25% | 2.16–2.25% |
| 5 | 941 | 50 | 5.31% | 0.67% |
| 7 | 314 | 31 | 9.87% | 0.42% |
| 9 | 127 | 23 | 18.11% | 0.31% |
| 11 | 57 | 6 | 10.53% | 0.08% |
| 13 | 23 | 2 | 8.70% | 0.03% |

Punishment at round 9 is over eight times as common **among chains
that reach the round** as at round 3. Yet on the original denominator,
round 9 accounts for fewer than one sixth as many punishment actions.
The two rates answer different questions. Neither establishes that
keeping a particular chain open would raise its chance of punishment.

At each round, the four integer regulator action counts must sum to
that round's count. The Table I note identifies acceptance as ending
the stage. We match the other three counts to the next plant round
and, through round 13, verify linkage of the single-round risk sets.
For reported percent in integer tenths `p`, a count `k` out of `n`
fits the displayed rounding if `(2p−1)n ≤ 2000k < (2p+1)n`. This
gives 38 coherent tuples at round 3, and one at each later single
round. The pooled 15+ row is not treated as an ordinary round.
The nine chains at round 14 are the final observed carry-out;
the reach bound below stops at round 13.

## An action count is not unique-chain reach

From rounds 3–13, between **160 and 279 chains** (2.16%–3.76% of
the original cohort) could have received at least one coded punishment.
The largest single-round count is a lower bound on unique reach, and
the sum of all actions is an upper bound. Both outer endpoints are
attainable given these published margins and nested risk sets. At the
low endpoint, subsequent punishments are assigned to continuing chains
already punished in round 3. At the high endpoint, all punishments
fall on distinct chains. Both reconstructions keep punished chains in
the next risk set and assign the other actions without violating the
observed counts. They are synthetic assignments demonstrating what
the aggregates allow, not reconstructions of the actual cases.

**Calibration boundary.** Distinguish exposure in the starting cohort,
an action rate among unresolved chains, unique chains touched, and a
sanction actually enforced or collected. These published rows do not
measure the last outcome or regime performance. Lean verifies the
arithmetic and encounter bounds, not record coding, causal effects,
or empirical applicability to political institutions. No simulator
defaults or worlds were changed.

## Reproduce

Pass the exact [author PDF](https://bpb-us-w2.wpmucdn.com/campuspress.yale.edu/dist/7/2986/files/2019/06/Econometrica-2018_Value-of-Regulatory-Discretion_Duflo-Greenstone-Ryan-Pande.pdf)
to check the transcribed cells before replay, or omit `--pdf` to
recheck the frozen arithmetic without it.

```sh
python3 -m empirical.gujarat_risk_sets.replay --pdf /path/to/author-table.pdf | diff -u empirical/gujarat_risk_sets/report.json -
python3 empirical/gujarat_risk_sets/independent.py /path/to/author-table.pdf | diff -u empirical/gujarat_risk_sets/INDEPENDENT.txt -
python3 -m unittest discover -s empirical/tests -p test_gujarat_risk_sets.py -v
bash lean/check.sh
```
