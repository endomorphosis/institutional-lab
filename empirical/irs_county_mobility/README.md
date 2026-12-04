# IRS matched-return county benchmark

This is an external **annual endpoint count** check, not a fit to the simulator,
a count of all residents, or a test of whether extraction makes households move.
The geographic panel was fixed before computing counts: Multnomah and Washington
counties in Oregon, and Clark County in Washington. It gives three identifiable
metro jurisdictions, spanning both same-state and cross-state edges. It is not
a representative sample. The 2022–2023 wave develops the observation check;
2023–2024 is reserved for a second-wave test using the exact metric in
[design.json](design.json). No numeric rows from the second wave were used to
construct this baseline.

| County | Published domestic arrivals | Published domestic departures | Same-county endpoints | Domestic net |
|---|---:|---:|---:|---:|
| Multnomah, OR | 29,535 | 30,295 | 326,539 | −760 |
| Washington, OR | 18,769 | 20,154 | 238,778 | −1,385 |
| Clark, WA | 15,130 | 13,477 | 205,923 | +1,653 |

The design uses N1 (matched individual income-tax returns), not N2 taxpayer
units' represented individuals, ACS persons, the separate state Gross Migration
file, AGI, or longitudinal household IDs. The IRS compares mailing addresses
on two matched filing-year returns. Same-county endpoints can include moves
within a county or moves away and back; moves missed through filing coverage
or address differences are not recovered. County changes have no observation
of motives, attempted moves, or rejected admission. The 2022–2023 matching
method changed relative to earlier waves; 2023–2024 reports no further nationwide
method change, but its guide discusses geocoding differences. These are
important caveats to wave comparisons, not adjustments invented here.

Each named county row contains the stayers and all published domestic arrivals
or departures, with a separate outside-panel remainder. This remainder is
conditional on published totals and the six published internal directed
edges. It does not impute suppressed routes, imply that each omitted route
was zero, or assert incomplete individual records sum to a true population.
A suppressed or missing required row makes the chosen benchmark unavailable.
Retained inflow/outflow records agree on every internal directed edge and
diagonal; these are redundant views of the same data, not independent samples.

The row denominators are direction-specific: departures plus stayers for
origin-conditional shares and arrivals plus stayers for destination-conditional
shares. Foreign flows are excluded. A three-site simulator without an outside
state cannot match these 24 shares as written; either add an explicit outside
account with a matched-record observation rule, or report a different,
within-panel-only conditional target separately. Do not count within-year
simulator events as these annual endpoints.

Source: [IRS 2022–2023](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2022-2023),
[2023–2024 release](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2023-2024),
[IRS user guide, sections C–E](https://www.irs.gov/pub/irs-soi/2324inpublicmigdoc.pdf).

To replay from the two county CSVs (download links/hashes in the design):

```sh
python -m empirical.irs_county_mobility.benchmark countyoutflow2223.csv countyinflow2223.csv
```

## Result on the reserved 2023–2024 wave

The development counts, panel, parser and scoring rule were
[published first](https://github.com/endomorphosis/institutional-lab/commit/0e188ca229c1e73c77599b35220c2f635a96c4e4).
The reserved CSVs were then read and scored with those rules unchanged. All
six directed pairs and three diagonals again agree across both directional
copies.

| County | Published domestic arrivals | Published domestic departures | Same-county endpoints | Domestic net |
|---|---:|---:|---:|---:|
| Multnomah, OR | 27,763 | 28,287 | 332,318 | −524 |
| Washington, OR | 18,357 | 18,978 | 242,891 | −621 |
| Clark, WA | 14,535 | 12,985 | 208,764 | +1,550 |

The frozen persistence baseline, which repeats each 2022–2023 conditional
share, gives **0.22912 percentage points** mean absolute error across its 24
shares, with the largest error **0.64562 points** (Multnomah outgoing same-county
share). This is a point of comparison for a later observer, not validation of
the simulator or evidence about the response to an institutional policy. The
errors are linked by row normalization and shared records. Also, the metric
includes the large same-county shares. An informative descriptive check for
the topology: 44,839 of the 60,250 reported departures from the three counties
went outside the panel (74.4%). A closed three-county model would miss that
category, even if it fit the much larger same-county counts.

[Exact report and file hashes](holdout.json).
Reproduce from the two 2023–2024 county CSVs using
`python -m empirical.irs_county_mobility.holdout countyoutflow2324.csv countyinflow2324.csv`.

### What a closed model cannot identify or match

The two gross directions matter even when the net is almost zero. The new
wave has **45,244 external arrivals and 44,839 external departures**, a total
of **90,083** cross-boundary endpoint changes, against net **+405**. In the
development wave the corresponding gross was 96,230 and net −492.
Inside-to-inside movements cancel in either panel net. These sums exclude
foreign endpoints and use the published domestic counts.

[Lean definitions and proofs](../../lean/OpenEndpoints.lean) distinguish
the claims:
- A net alone only lower-bounds gross by its absolute value, and with no
  capacity bound there is no finite upper bound. At a fixed net `n`, choose
  external departures `d ≥ max(0,−n)`, arrivals are `d+n`, and gross is
  `n+2d`. If caps `D` and `A` are given for departures and arrivals, the
  exact admissible interval for `d` ends at `min(D,A−n)`. These are
  conditional bounds; the IRS data do not identify the caps of a simulation.
- If a prediction forces its outside share to zero, but is scored against
  one of the observed four-category endpoint rows, its total variation
  distance is at least the observed outside share. With a common positive
  denominator, twice that outside numerator lower-bounds the
  absolute-count sum (the L1 norm). The bound is sharp **for each row**:
  assigning the missing mass to any one inside category and leaving the
  others unchanged attains it. This witness is not a fitted demographic
  process or a joint transition matrix for all the inbound and outbound rows.

| Held-out county | Minimum outgoing TV | Minimum incoming TV |
|---|---:|---:|
| Multnomah, OR | 5.792 points | 6.005 points |
| Washington, OR | 5.180 points | 4.947 points |
| Clark, WA | 4.683 points | 4.790 points |

These are total variation distances on the full directional endpoint
distribution (including same-county), not the mover-only 74.4% external
departure share and not the earlier mean absolute per-cell score. The
arithmetic is exact in the [projection report](closure_bound.json);
`python -m empirical.irs_county_mobility.closure_bound` reproduces it without
network access. Neither nonidentifiability from net nor closure
misspecification establishes a causal response to extraction.

### Simulation observation bridge

The opt-in [endpoint observer](../../institutional_lab/open_endpoint_observer.py)
requires the caller to supply two identity/location snapshots. Inside-to-outside
and outside-to-inside endpoints require an **explicit** outside location on the
opposite side under the same identity. IDs absent from one snapshot are
reported separately by their observed geography, not silently interpreted as
departures or arrivals. Matched outside-to-outside units are counted only for
reconciliation. A move out and back before the endpoint does not create a
cross-boundary endpoint count. Duplicate IDs and unknown locations are rejected.

The [replay](../../validation/open_endpoint_observer/report.json) illustrates
why the distinction matters even before adding an outside option: eight old
native no-request scenarios record 248 person-move events by 177 people but
only 161 different matched start/end locations. Twelve matched movers returned
to their start location, and four movers lack a live final endpoint. These are
synthetic person counts over seven simulator ticks, **not** one-year IRS counts
or evidence about the time scale.

The [comparison adapter](simulation_bridge.py) requires an explicit one-year
window and a simulated filing-unit declaration; it refuses person/household
inputs or missing directional denominators. Declaration is not verification
of a crosswalk: a caller still must separately justify how to generate stable
simulated filing units, their observation coverage, the annual duration and
the outside state. The existing engine is not enriched with these assumptions
merely by using this observer. The scoring routine returns arithmetic under
that contract, not a model fit, prediction or causal validation.

### Why matching both directions still does not identify owner incentives

An opt-in [one-window assay](open_policy.py) completes the 2022–2023 development
table with a single unobserved cell: `s`, the number of initially external
matched returns whose next address is also external to the three-county panel.
It is not a count of people who made no move. Every `s ≥ 0` reproduces **all**
observed origin- and destination-conditional rows at baseline. The implied
outside origin has mass `s + 47,869`; it is neither an unconstrained stream
of new arrivals nor the total US population. This stylized completion excludes
unmatched or disappearing tax records, births and deaths. The reserved wave
was not used for the assay.

Hold origin stocks fixed within each paired comparison. Let `k` scale the
weights for every route into the focal county, including a focal stayer,
and renormalize each origin row. Other destinations retain their relative
odds. This specified one-window response introduces no new positive routes,
preference estimates, moving frictions or capacity feedback. The same fixed
response rule is used in every completion. The owner can choose reform,
receiving one unit per final focal filing-unit equivalent, or extraction,
receiving an illustrative **1.5%** more per final focal equivalent but making
the focal destination less attractive. These are stipulated receipts, not
dollar amounts, welfare or asset values; no fixed expenses, multi-window
feedback or forecasts are included.

For `k = 0.9`, the preferred policy really does reverse in the synthetic
assay, **although the observed baseline and even the full policy-induced
departure response of current focal residents are unchanged**:

| Focal county | Extract minus reform, s = 0 | s = 47,869 | s = 478,690 | Finite switch (integer s) |
|---|---:|---:|---:|---|
| Multnomah, OR | +341.06 | −215.94 | −651.43 | Reform from 20,825 |
| Washington, OR | +246.25 | +63.29 | −82.54 | Reform from 100,046 |
| Clark, WA | +603.87 | +483.48 | +387.06 | Extract for every s ≥ 0 |

The variation is the number of would-be newcomers choosing the focal
county, not differences in incumbent flight. With **k = 0.5**, reform
strictly dominates at the same premium in all three counties for every
nonnegative finite `s`. Neither stimulus magnitude nor premium is an
estimate. These are counterexamples to identifying the choice from the
three-county table alone under this response family, not regime comparisons,
observed choices, or evidence against all versions of exit discipline.

If `a` is baseline exterior arrivals in the focal county, `b` the other
inside destinations' exterior arrivals, and `I` the fixed contributions
from inside origins after extraction, then its final focal mass is exactly

```text
I + k*a + k*(1-k)*a^2 / (s + b + k*a).
```

When `a > 0` and `0 < k < 1`, the last term falls strictly with `s`.
The report includes the exact premium thresholds, the unattained endpoint
limit and any finite continuous crossing before rounding to an integer
reservoir. The [Lean audit](../../lean/OpenEndpoints.lean) covers the
monotonicity of the cleared-denominator preference score for positive
margin and the strictly positive zero-margin score. It does not formalize
the CSV reconstruction or establish the applicability of the behavioral rule.

[Exact ledgers and break-even frontiers](open_policy.json). Reproduce with
`python -m empirical.irs_county_mobility.open_policy`. Check the retained
exact fractions via an independently implemented odds calculation against
the original development CSVs:

```sh
python -m empirical.irs_county_mobility.open_policy_review countyoutflow2223.csv countyinflow2223.csv
```

### What public county-of-origin rows rule out

The previous section deliberately used only the three-county observation
table. The same **development** files also contain additional records
that restrict some of those completions. The destination and origin files
agree on **3,140 published same-county filing-unit counts outside the
panel**, totaling **126,975,643**. The filter is the 50 states and DC,
excluding state-level and special aggregate codes and the three panel
counties. This is a disjoint **lower bound** on the nationwide statistical
outside-to-outside cell; cross-county moves that stayed outside the panel
are not needed. It is not a behavioral exposure count or a statement that
every county was observed.

Under the old **single pooled exterior row**, this lower bound is far
above both simulated crossings. It eliminates the low-pool extraction
witnesses for Multnomah and Washington counties **when the exterior is
interpreted as the nationwide pool and responds as a single row**. The
second test below relaxes that pooling assumption without requiring a
complete outside origin matrix.

Use a separate origin row for each exterior county and the *same* odds
multiplier `k` at each origin. If a published origin county has `a`
matched returns to the focal destination and `h` same-county endpoints,
its total mass is at least `a+h`. The response is
`k*a + k*(1-k)*a^2 / (d+k*a)`, where `d` is nonfocal origin mass.
Since `d ≥ h`, the cell's post-shock mass lies between `k*a` and
`k*a*(a+h)/(h+k*a)`. If the route or diagonal was not identified, do not
impute it: allow the remaining published focal arrivals to retain any
aggregate between `k` times baseline and the entire baseline. Summing
these intervals gives a conservative bound, not a claim about attainable
endpoints of a joint matrix. The files agree on 373 published detailed
exterior-to-panel routes covered by the diagonal check. IRS describes
how small county routes are combined or withheld in its
[development-wave guide, §§ D and E](https://www.irs.gov/pub/irs-soi/2223inpublicmigdoc.pdf).

At the same illustrative 1.5% receipt premium and `k = 0.9`, exact
bounds on **extract minus reform receipts** (rounded here) are:

| Focal county | External arrivals with matched route & diagonal | Nationwide, pooled | Separate outside county rows |
|---|---:|---:|---:|
| Multnomah, OR | 19,325 / 23,278 | [−745.85, −745.46] | [−745.85, −334.76] |
| Washington, OR | 10,300 / 13,553 | [−114.49, −114.36] | [−114.49, +219.37] |
| Clark, WA | 8,011 / 11,038 | [+365.87, +365.96] | [+365.87, +675.30] |

In this scenario the source evidence certifies reform in Multnomah and
extraction in Clark under either model. It does not certify either sign
for Washington once origin heterogeneity and unresolved flows are allowed.
An interval containing zero is not a witness that both signs are
attainable. At `k = 0.5` all three still favor reform throughout both
bounds. The existing held-out scores are unchanged.

These calculations hold only for the prior stylized endpoint-receipt
accounting and a common odds shock on the **entire** represented origin
row. Neither nationally matched returns nor an origin diagonal measures
who is able to migrate or would respond to extraction. A policy affecting
a small eligible subpopulation of a county need not reweight the odds of
the whole county. No migration cause, behavior parameter, capacity, or
dominance of one actual regime is estimated.

[Exact report](origin_bounds.json); [Lean clearing and cap lemmas](../../lean/OpenEndpoints.lean).
To reproduce and independently check from both development CSVs:

```sh
python -m empirical.irs_county_mobility.origin_bounds countyoutflow2223.csv countyinflow2223.csv
python -m empirical.irs_county_mobility.origin_bounds_review countyoutflow2223.csv countyinflow2223.csv
```

### How much of the outside market would have to respond?

A second sensitivity separates having observed a route from knowing how
many potential entrants would respond to extraction. It keeps the inside
origins' shock, the premium and the observed baseline fixed. For each
*resolved* origin, a stipulated share `c` of both its focal and nonfocal
baseline mass is exposed to the odds shock. The rest of that row does not
respond. This is **proportional exposure within each row**; it does not cover
selective eligibility correlated with the destination. A different share is
not inferred for each county. The unresolved exterior flow is represented
only by an aggregate loss ratio `u` relative to the maximal `(1-k)` loss.
No suppressed county-level route or identity is reconstructed.

If `E` is the extract-minus-reform receipt difference with no exterior
response, `g` is the extraction receipt multiplier, `[L,H]` bounds the
resolved arrivals lost under full exposure, and `U` is the unresolved
loss cap, then the new receipt difference is in

```text
[E - g*(c*H + u*U), E - g*(c*L + u*U)].
```

A strict sign for both endpoints certifies a choice. The exact coverage
thresholds are `(E/g-u*U)/H` for guaranteed extraction strictly below, and
`(E/g-u*U)/L` for guaranteed reform strictly above. Thresholds outside
0–100% are not rounded back into the feasible interval. The [Lean
lemmas](../../lean/OpenEndpoints.lean) cover the interval and strict sign
implications after clearing denominators.

At `k = 0.9` and a 1.5% premium:

- **Multnomah:** if the unresolved flow does not respond, reform is
  guaranteed above 82.85% resolved exposure; extraction below 82.43%.
  With unresolved loss at 90% of its maximum, the reform cutoff falls
  to 64.34%. At half exposure the model instead favors extraction.
- **Washington, OR:** at full resolved exposure, the model favors
  extraction when unresolved loss reaches 50% of its maximum (+50.60 to
  +54.28), and reform when it reaches 90% (−81.47 to −77.79). Both are finite counterfactual response specifications with
  the same public baseline, not just signs included in the older outer
  interval. At that stronger unresolved response, reform requires more
  than 92.53% resolved exposure to be guaranteed.
- **Clark:** extraction remains strictly preferred throughout this
  family, even at full exposure and the maximal unresolved loss.
  At `k = 0.5` all three favor reform throughout.

For the finite demonstrations the unresolved response can be realized
by a hypothetical aggregate row with `a` baseline focal arrivals and
nonfocal mass `k*a*u/(1-u)`. The stronger case uses `u=0.9`, not the
infinite-row limiting case. This row illustrates a response; it is **not**
a claim that either setup is a geographically feasible completion of
every IRS record, nor that the modeled policy caused any observed move.
The exposure parameters are unestimated. The previous held-out benchmark
and native simulation remain unchanged.

[Exact thresholds and scenario ledgers](exposure_frontier.json).
Reproduce with `python -m empirical.irs_county_mobility.exposure_frontier`
and run `python -m empirical.irs_county_mobility.exposure_frontier_review`
for an independent receipt and response calculation.

For the same panel and four source CSVs, the
[year-2 reported AGI boundary benchmark](../../docs/IRS_COUNTY_AGI_BALANCE.md)
keeps mover counts and reported income separate and compares prior-wave
income rates conditional on observed later volumes. It does not change
the original N1 benchmark or its holdout.

The [boundary rate-transfer check](../../docs/IRS_COUNTY_BOUNDARY_RATE_TRANSFER.md)
extends that conditional comparison to every nonempty subset and shows
why gross and net errors need separate validation at a specified boundary.
