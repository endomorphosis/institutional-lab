# Widening the admission ceiling did not preserve the mover set

The [frozen admission-only panel](REGIME_ADMISSION_EXIT_RESULTS.md)
found that opening the receiving ceiling from 32 to 36 improved
neo-monarchy’s **relative** exit response in distinct founder crossings
against both alternatives. The net counts do not say who actually
crossed under each ceiling. This retrospective replay pairs the same
opening founder in the two exit-on arms within each ecology, seed and
physical placement. Physical population capacity stays 36 in both.

## Archived model result

A crossing means joining a logged, committed household move. A founder
can cross more than once but enters each cell below only once. There are
480 paired founder records per opening regime; movers keep their opening
regime. The 48 exit-off matched pairs have no crossings, so the change in
exit-on counts also gives the exit-on minus exit-off change across ceilings.

| Opening regime | Neither | Tight 32 only | Wide 36 only | Both | Wide minus tight |
|---|---:|---:|---:|---:|---:|
| Neo-monarchy | 215 | 2 | 10 | 253 | +8 |
| Resident vote | 265 | 4 | 2 | 209 | −2 |
| Hereditary rule | 130 | 1 | 2 | 347 | +1 |

Neo-monarchy has **eight more wide-only crossers** than either comparator.
It has two fewer tight-only crossers than resident vote, so its relative
net gain is **+10/480**. It has one more tight-only crosser than hereditary
rule, so that relative net gain is **+7/480**. In all, 14 founders cross
only under the wider ceiling and seven only under the tighter ceiling.
There is also one first-crossing tick change and four first-destination
changes among founders who cross under both.

## Following the denial records, not equating them with people

There are **63 tight-arm policy-capacity denial events** across all
households, including repeats and events that can include nonfounders.
They touch 55 distinct opening-founder records: 23 have such a denial
only after their first crossing, seven have a denial followed by their
first crossing in the tight arm, and 25 never cross in that arm. An
earlier event within a tick counts as earlier. Of those 25, **14 cross
in the wide arm**, all with a first destination that appears among their
tight-arm policy-capacity denials. The other 11 do not cross in either
arm. This is not an event-to-event match: there is no claim that a
particular request, household composition, or queue state was identical.

If founder IDs were hidden and only tight/wide mover counts within each
placement, ecology, seed and origin were retained, the sharp possible
numbers crossing only under the tight ceiling would be **2–80** for
neo-monarchy, **4–84** for voting and **1–99** for hereditary rule. For a
stratum of size N with T tight and W wide crossers, the interval is
[max(0,T−W), min(T,N−W)]. Summing endpoints is valid if each stratum can
be rematched separately. These are counting bounds, not confidence
intervals or credible changes in behavior.

## Formal and evidence boundary

[Lean 4](../lean/AdmissionCeilingChurn.lean) proves the net decomposition
and feasible lost-count interval, and gives a finite counterexample to
“positive net implies nobody loses a crossing.” The replay checks the
pinned archive against the retained score and uses ordered founder IDs;
the proofs do not certify these model paths.

Widening can change the rest of the simulated world, including realized
occupancy, households and later choices. The matching does not identify
why a particular crossing disappears, treat a recorded denial as a
permanent inability to exit, or measure welfare. Four reused seeds and
eight ticks do not support population inference. No worlds were rerun,
no parameters changed, and no empirical calibration or real-world regime
comparison is added. For calibration, collect linked attempts, reasons,
subsequent destinations and observation windows rather than using
denial-event counts as a count of people without exit.

[Exact report](../validation/regime_admission_exit_prospective/ceiling_churn_report.json)
keeps pooled, ecology and seed-by-ecology results.

```sh
python3 -m validation.regime_admission_exit_prospective.ceiling_churn
python3 -m unittest discover -s empirical/tests -p test_admission_ceiling_churn.py -v
```
