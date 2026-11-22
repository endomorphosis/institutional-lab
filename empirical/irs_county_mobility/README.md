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
