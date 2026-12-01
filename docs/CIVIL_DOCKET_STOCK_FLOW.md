# Federal civil docket: speed of dispositions versus age of pending cases

A model that uses one number for access to civil redress can miss an
important distinction. A court can dispose of a typical *completed* case
more quickly while a larger share of its *open* docket is old. A replay
of official federal district statistics makes this a checkable constraint
on an observation model, not a result about the best institutional regime.

## Observations

The projection takes the same 93 district columns from the Administrative
Office of the U.S. Courts' circuit-comparison tables for the years ending
[June 2025](https://www.uscourts.gov/sites/default/files/document/fcms_na_distcomparison0630.2025.pdf)
and [June 2026](https://www.uscourts.gov/sites/default/files/document/fcms_na_distcomparison0630.2026.pdf).
It covers the eleven numbered circuit pages, including the territorial
columns that appear on those pages, and does not add the District of
Columbia. Each district-year retains the median filing-to-disposition
time in months, and the count and separate published percentage of
pending civil cases over three years old. The percentage is **not**
reconstructed from the overall docket, which includes other case types.

The [Administrative Office's definitions](https://www.uscourts.gov/sites/default/files/document/explanation-of-selected-terms-march-2025.pdf)
exclude specified civil categories from the duration median, including
prisoner petitions, certain immigration matters, and enumerated other
cases. The pending-age profile includes cases on appeal in other courts,
unlike the Civil Justice Reform Act reports. These statistics are neither
the same risk set nor a common inception cohort. A disposition need not
be a trial, a favorable outcome, or effective relief.

## Exact comparison at displayed precision

Lower values are favorable *on the named measures only*. Two districts
have opposite orderings if the one with the lower completed-case median
has the higher aged share. Count each unordered pair once, and keep
ties and unreported metrics separate. The within-circuit calculation
uses the same rule restricted to districts on the same page.

| June endpoint | Opposite order, all pairs | Opposite order, within-circuit pairs |
| --- | ---: | ---: |
| 2025 | 1,511 / 4,278 | 130 / 383 |
| 2026 | 1,636 / 4,278 | 145 / 383 |

From 2025 to 2026, 41 of 93 districts moved in opposite directions on
the two measures: 11 had a falling median and rising aged share; 30
had a rising median and falling aged share. The Southern District of
Illinois moved from 13.6 to 9.3 months on the completed-case median
while its aged share rose from 17.6% to 42.3% and its reported aged
count from 1,372 to 3,530. This does not say that the same cases sped
up or waited longer.

As a precision sensitivity check, allow each displayed value to be off
by half its last displayed unit independently. A difference of at least
two units is strictly ordered even at the worst ends of the two intervals.
This is sufficient and, for integer displayed gaps with both endpoints
of the error bands included, an adjacent gap can tie. Under that
assumption 1,562 of the 1,636 cross-district oppositions in 2026 and
33 of the 41 within-district changes survive. This is not a model of
sampling, measurement, or reporting error beyond the displayed digits.

## Model and formal implications

Neither a faster disposition median nor a smaller old-case share
identifies better remedy or higher throughput, an individual's time to
redress, or a regime effect. Completion and open age can move differently
with filing mix, calendar shocks and pending-case selection. Pair counts
reuse districts and are descriptive, not independent trials. The benchmark
does not assign scores to neomonarchy or voting, fit a docket simulation,
or modify the frozen panel. A future model comparison should retain
separate clocks and denominators and not give one regime credit for
clearing easy cases while ignoring the rest of its unresolved docket.

Lean 4 proves, in integer-scaled units, that opposite orderings survive the half-unit
bands and that adjacent printed values can admit a tie. It proves no
claim about the PDFs, true measurement error, court behavior, or the
causal effect of institutions.

Run `python3 -m empirical.civil_docket.replay` to reproduce the exact report.
The offline projection pins the two PDF URLs and digests. Re-extract with
`python3 -m empirical.civil_docket.extract DIRECTORY`, where the source
files are named `cmp-2025.pdf` and `cmp-2026.pdf` and Poppler is available.

The [separate docket priority fixture](DOCKET_PRIORITY_FIXTURE.md) stress-tests
those different denominators and a third, delivered-relief clock using wholly
synthetic inputs.

A [case-weighted burden follow-up](CIVIL_DOCKET_BURDEN.md) bounds the implied
pending stock and contrasts counts, pooled shares, and equal-district shares.
