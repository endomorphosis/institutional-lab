# What a calendar snapshot misses in Archigos

The [synthetic snapshot test](SUCCESSION_SNAPSHOT_COARSENING.md) found that
sparse observation can hide succession changes, sometimes reversing a
paired-seed comparison. This follow-up holds the historical archive fixed
and changes only when we inspect it. It supplies a measurement benchmark,
not a calibration of which institutional mechanism produced succession.

## Replay and denominator

Use all 3,409 spells in the pinned author-hosted [Archigos 4.1
release](https://rochester.edu/college/faculty/hgoemans/data.htm) to reconstruct
effective leaders within each of 188 archive state codes, without filtering
by entry type or discarding a spell that started before the observation
window. Inspect monthly on the first, fifteenth, or last day, or quarterly on
the first day, with common anchors 1980-01-01 and 2010-01-01. The window comes
from the [earlier held-out cohort](ARCHIGOS_SPELL_CLOCKS.md), but here it limits
observation and event dates, not spell entry. No forecast is fitted.

For the main convention, a positive-duration spell is visible on its start
date but not its end date; count the ends in (left, right]. The sensitivity
takes the snapshot before same-day changes and counts ends in [left, right).
These are calendar conventions, not verified times of day. A zero-day spell
cannot be sampled under either rule but its recorded exit remains in the
reference. Still-in-office observation limits are not exits. Only adjacent
positive-duration spells sharing a boundary form continuous coverage.
A gap, even one calendar day or with both bookend leaders observed, is not
treated as vacancy or assigned a person. One-day date gaps may themselves
reflect recording conventions rather than actual uncertainty about the office;
this strict rule deliberately leaves them out of the paired comparison.

Count an apparent change only between two covered snapshots with different
archive person IDs. Compare it to the number of archived spell ends in that
same interval. With one archived end and a change we can match it to the
unique end *using the archive*, not infer its cause from the snapshots.
With two or more ends we do not choose which cause the apparent change
represents. The report preserves these distinctions by exit code and records
excluded ends separately. The [Tunisia case](https://www.rochester.edu/college/faculty/hgoemans/Archigos_4.1.pdf#page=660)
illustrates the mechanism: January 1 to February 1, 2011 hides Mohamed
Ghannouchi's January 14–15 spell. There is one apparent change across an
irregular end and a regular end. This case is outside the observation window and
is not counted in the tables.

## Results against the archived record

Main date convention. “Short spells seen” counts distinct source spells among
44 spells of at most 30 days strictly inside the anchor dates, including any
zero-day spells; this is a separate ascertainment check and is not restricted
to intervals eligible for the turnover comparison.

| Snapshot calendar | Covered ends | Apparent changes | Ends without a unique match | Short spells seen |
| --- | ---: | ---: | ---: | ---: |
| Month start | 779 | 757 | 43 | 15 |
| Month middle | 779 | 756 | 43 | 15 |
| Month end | 782 | 761 | 41 | 19 |
| Quarter start | 768 | 726 | 74 | 3 |

For example, month-start snapshots fall short by **22** counted changes, but
**43** covered ends have no unique match, including 8 of 94 irregular and 30
of 630 regular ends. The raw reference count is 933 under either convention;
154 are outside eligible month-start intervals under the main convention.
Do not interpret the losses as individual missed-cause labels.

On the *same covered state-quarters*, month-start snapshots recover **746**
apparent changes versus **726** at quarter starts, against **768** archived
ends. Under the alternate date convention the comparison is **750 vs 728**,
against **771** archived ends. Four covered state-quarters under each
convention contain an intervening different person but end with the original
person. The month-start vs quarter-start comparison on different eligible
intervals would confound coverage with cadence. Other calendars are shown as
descriptive sensitivities with their own denominators, not as matched
comparisons. No confidence interval or causal estimate is implied.

**Lean 4:** SparseOfficeSnapshots.matched_calendar_refinement proves that on
a fixed list of eligible windows the pooled coarse count cannot exceed the
pooled finer count retaining the same bookends. It does not certify dates,
coverage, spell ordering, causes, or the Python implementation.

**Use:** Apply the same observation and eligibility rule to simulation output
before comparing turnover with a sparse roster. Do not treat this constructed
calendar as another archive's collection protocol, transfer these rates to
ownership or inheritance, or infer an effect of regime type. No simulator
parameter, likelihood, or institutional ranking was changed.

**Reproduce** with Python and pandas 2.2.3:

    python3 -m empirical.archigos_calendar_observation.assay /path/to/Archigos_4.1_stata14.dta

The [out-of-time calibration check](ARCHIGOS_SNAPSHOT_CALIBRATION.md) asks
whether frozen corrections improve interval scores and state-level totals.
