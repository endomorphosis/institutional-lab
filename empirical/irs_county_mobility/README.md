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
