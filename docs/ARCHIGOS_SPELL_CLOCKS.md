# A modern effective-leader exit-clock benchmark

Historical royal reigns are one clock, not a calibration target for every
political institution. This independent benchmark uses [Archigos 4.1's
author-hosted release](https://rochester.edu/college/faculty/hgoemans/data.htm)
and [its definitions](https://www.rochester.edu/college/faculty/hgoemans/Archigos_4.1.pdf).
Archigos records spells of effective national leaders, not all monarchs,
ceremonial heads, family transfers, terms, or owners of state assets.
Regular and irregular **entry** are archive categories, not regime labels.
The same leader can contribute multiple spells.

For each spell, ask whether its exit was **irregular** by the first or fifth
calendar-year anniversary (inclusive). The alternate broad endpoint also
includes exits coded Foreign, a separate archive category. Other known exits
within the horizon, including regular departure and death in office, are
competing events and count as no target event. A spell documented in office
through the horizon is also a non-event by that horizon. One documented in
office only to an earlier cutoff remains unresolved. Use each record's actual
observation date, not the latest date in the release; some still-in-office rows
end in 2014. An unknown exit type by the horizon remains unresolved. Leap-day
anniversaries fall on February 28 in non-leap years. The denominator retains
unresolved spells; allowing each to be an event or not gives the two incidence
endpoints.

## Empirical comparison

Of 3,409 source spells, 655 start in 1950–1974 (training), 954 in 1980–2009
(held out), and 196 in 2010–2015 (right edge). The 1975–1979 gap keeps all
five-year training horizons before the held-out window. No early departures
are trimmed. Foreign-imposition and unknown entries are tabulated separately
as Other and excluded from the two forecasts.

| Strict irregular exit within five years | Regular entry | Irregular entry |
| --- | ---: | ---: |
| Training | 54/493 (11.0%) | 59/159 (37.1%) |
| Held out | 47/838 (5.6%) | 24/106 (22.6%) |
| Right edge | 3 confirmed, 95 unresolved / 185 (1.6–53.0%) | 1 confirmed, 2 unresolved / 11 (9.1–27.3%) |

The older rates overpredict both entry groups in the held-out period. The
right-edge incidence ranges overlap. These are descriptive spell frequencies or
identification bounds, not confidence intervals or an estimate of the effect
of an irregular entry. Starts before 1950 are not used; periods and states have
different coverage and may contribute very differently. No geographic
reweighting is applied.

## Predictive check, not a regime finding

Estimate two frozen baselines on 1950–1974: a pooled binary event frequency and
two frequencies split by entry type. Score both on the *same* regular and
irregular spells outside training. Positive Brier(pooled) − Brier(split)
favors the split. For unresolved outcomes, take the smaller and larger of the
two possible paired per-spell Brier differences, preserving the same imputed
label for both predictions.

| Endpoint | 1980–2009 score gap | 2010–2015 score-gap bounds |
| --- | ---: | ---: |
| 1-year strict | +0.00191 | [−0.00689, +0.00292] |
| 1-year broad | +0.00274 | [−0.00668, +0.00347] |
| 5-year strict | +0.00763 | [−0.05078, +0.01509] |
| 5-year broad | +0.00931 | [−0.05142, +0.01608] |

All four improvements are descriptive with no sampling or cluster interval.
The holdout is chronological within a single retrospective release, not a
prospective prediction exercise. The right edge cannot rank the forecasts
without extra assumptions; 97 of 196 spells are unresolved at five years.
A useful simulation target is the out-of-time shape of exit incidence, not
equality to the pooled rates or treating irregular entry as a mechanism.
State composition, coding, political context, repeat leaders, and unobserved
selection into entry types remain uncontrolled. Do not use this result as a
causal regime comparison, a dynastic-retention estimate, or a parameter change.

**Lean 4:** LeaderSpellHorizon proves when the date alone admits both event
and non-event completions and bounds the completed event count. It does not
certify the archives, group definitions, parsing, forecasts, or causal
interpretation. No simulation defaults are changed.

**Reproduce:** Download the Stata 14 file linked by the authors. The report
pins its SHA-256, stores only aggregates from the archive, and is regenerated
with Python plus pandas 2.2.3:

    python3 -m empirical.archigos_spell_clocks.assay /path/to/Archigos_4.1_stata14.dta

See the [H-DATA follow-up](ARCHIGOS_HDATA_FOLLOWUP.md) for an overlap audit and conditional five-year continuation sensitivity without relabeling this benchmark.

The [state-code concentration audit](ARCHIGOS_POLITY_CONCENTRATION.md) checks whether the frozen holdout score gains survive different weights and adverse block deletion.

The [competing-risk benchmark](ARCHIGOS_COMPETING_RISKS.md) distinguishes
four departure types and continued office, using a paired multiclass score.

The [calendar observation replay](ARCHIGOS_CALENDAR_OBSERVATION.md) measures
how many archived ends disappear when only sparse incumbent snapshots are
compared and isolates cadence on common coverage.
