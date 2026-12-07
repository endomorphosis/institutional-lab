# A resolved appeal is not proof of restored service

For a fair comparison of institutional oversight and competition, keep
three stages separate: a decision on an appeal, a favorable disposition
on the disputed service, and implementation of relief. A reported decision
is not itself evidence that an institution restored a service or that
the person could use it in time. That distinction applies symmetrically
to public and privately administered institutions.

## Observed: CMS performance-year 2024 plan reports

The [2024 MCPAR public-use file](https://data.medicaid.gov/dataset/66da70e7-228e-41aa-b041-6f9e433ff237)
records data that states submitted for managed care programs and plans.
The [CMS release notes](https://www.medicaid.gov/medicaid/managed-care/guidance/medicaid-and-chip-managed-care-reporting/public-access-state-submitted-mcpars)
explain that one performance year can contain different rating periods.
The [data dictionary](https://www.medicaid.gov/medicaid/downloads/MCPAR_PUF_Data_Dictionary.xlsx)
defines the topic as resolved appeals concerning reduction, suspension,
or termination of previously authorized service. It defines resolution as
a plan decision regardless of favorability or later review. The dictionary
calls the two success categories "in favor" and "in partial favor"; below,
"full" is shorthand for the separately reported in-favor item, not an
audit of the underlying decision or implementation. The scope key is
state, program, reporting dates and plan name; it is not a nationwide
deduplication of plans or people.

Among 676 keys, 282 lack at least one numeric input (39 total, 7 next
topic, 236 next disposition). Among the remaining 394, none report a topic
count above the total, but 163 disposition sums disagree with their
respective totals. There are 57 above and 106 below. Their signed
differences net to +186 while their absolute differences sum to 40,362.
Pooling can hide much larger discrepancies. These differences are reporting
diagnostics, not counts of errors adjudicated or people harmed. N/A and NR
remain distinct from zero. The outcome questions were added in August 2024
per the dictionary; the screened sample is not a nationally representative
cohort.

## Conditional result: what the separate margins permit

The 231 arithmetically reconciled keys span 25 state labels. They report
244,920 resolved appeals, including 13,433 in the specified topic (123
topic-positive keys). There are 84,221 decisions reported in favor, 8,616
partial, and 152,083 denied **across all topics** in those keys. Assuming
that each reconciled key's topic and disposition counts describe the same
case set with exhaustive, mutually exclusive dispositions:

| Disposition among the 13,433 topic appeals | Plan-key sharp count range | Share range | Pooled-only count range |
|---|---:|---:|---:|
| In favor (separate from partial) | 3,267–10,142 | 24.32%–75.50% | 0–13,433 |
| In favor or partial | 3,347–10,951 | 24.92%–81.52% | 0–13,433 |
| Denied | 2,482–10,086 | 18.48%–75.08% | 0–13,433 |

If a key has total `n`, topic count `t` and disposition count `f`,
its joint count `x` gives the four cells `x, t−x, f−x, n−t−f+x`.
Nonnegativity is equivalent to `max(0,t+f−n) ≤ x ≤ min(t,f)`.
Both ends are attainable separately for each reported outcome under the
common-universe assumption. Within each key the grouped favorable and
denied margins are complements. The separate table rows are not three
independently selectable values: nested outcomes must obey nesting and
complementarity. Arithmetic reconciliation does not verify that a plan
used the same universe in practice.

## Formal and model boundaries

Lean proves margin feasibility, endpoint sharpness, complementarity, and
two-key pooling containment. Iteration gives the multi-key comparison.
A separate SQL replay and literal finite-table checks verify the aggregate
arithmetic. Neither is evidence about implementation, care received, delay,
appeals that never reach resolution, or replacements for services. Do not
fit an effective-remedy parameter to this range. A future empirical bridge
needs linked appeal scope, ruling and delivery dates or independently
observed implementation. No simulation assumptions, defaults, or regime
rankings changed.

## Reproduce

From the repository root:

```sh
python empirical/medicaid_appeal_remedy/replay.py > /tmp/appeal-remedy.json
cmp /tmp/appeal-remedy.json empirical/medicaid_appeal_remedy/report.json
python -m unittest empirical.tests.test_medicaid_appeal_remedy -v
```

`sources.json` pins the public CSV, official dictionary and frozen
projection. To replay from downloaded bytes instead, pass
`--raw PATH --dictionary PATH --projection-output PATH` and compare
both outputs to the frozen artifacts. The input pins reject silently
revised exports. The standard test uses the projection without network.
