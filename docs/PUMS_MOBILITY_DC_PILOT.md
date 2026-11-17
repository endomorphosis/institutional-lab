# Separate DC PUMS mobility uncertainty pilot

This is a **2024 District of Columbia, one-year PUMS pilot**, not a covariance
correction for the existing B07001 table benchmark. DC is a bounded engineering
pilot, not a representative geographic sample or untouched validation set.

## Reproduce

From repository root:

```sh
python3 -m empirical.pums_mobility.pilot
python3 -m empirical.pums_mobility.pilot --source-zip /path/to/csv_pdc.zip
python3 -m unittest empirical.tests.test_pums_mobility -v
```

The retained report is `validation/pums_mobility_dc/report.json`.

## Pilot result

The 6,547 person records contain 6,492 people aged at least one. Weighted
age-one-plus population is 695,294; 138,876 have changed residence.
The estimated share is **19.9737%**, with SDR sampling standard error
**0.9948 percentage points** and approximate 90% margin of error
**1.6364 percentage points**. These are PUMS design-based sampling summaries,
not uncertainty for B07001, causal effects or an error model for our prior
forecast comparison.

Verification estimates match exactly: total population 702,250, age 0–4
population 39,054, and age 20–24 population 52,711. Their computed standard
errors round to the published 0, 524 and 1,456 respectively; the published
rounded margins of error also match.

## Official sources and distinct estimand

Sources are the official DC person archive, PUMS data dictionary and published
PUMS verification estimates. Source URLs, byte sizes and SHA-256 hashes are in
`empirical/pums_mobility/manifest.json`. The repository retains only aggregate
weight sums and a DC excerpt of published verification statistics; it contains
no person records or household identifiers.

- [DC person archive](https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_pdc.zip)
- [2024 dictionary](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2024.txt)
- [Official verification estimates](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/estimates/pums_estimates_24.csv)
- [PUMS accuracy and SDR guidance](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/accuracy/2024AccuracyPUMS.pdf)

Universe: current DC PUMS residents aged at least one, including household and
group-quarters persons. MIG=1 denotes the same house one year ago. MIG=2 or 3
denotes changed residence; the latter two categories are deliberately combined.
AGEP=0 is excluded from this denominator and must have blank MIG. The dictionary
distinguishes outside-US-and-Puerto-Rico residence from a different house in
US-or-Puerto-Rico; this pilot does not reconstruct B07001's five categories.

This measures current-resident endpoint composition, not departures, total moves,
migration motives, household moving decisions or institutional responses.
The PUMS subsample and disclosure processing differ from the published
full-sample ACS tables, so agreement with B07001 is neither required nor claimed.

## Estimation and checks

PWGTP supplies the full-sample weighted totals. PWGTP1 through PWGTP80 supply
the 80 successive-difference replicate totals. Signed replicate weights are
preserved, never clipped; ordinary person weights must be positive.

For each ratio, the numerator **and denominator** are recomputed with the same
replicate weight. The SDR variance is `(4/80)*sum((replicate-full)^2)`.
This is not the variance across 80 independent observations. Displayed standard
errors are square roots of the rational variance; approximate 90% margins of
error use the published 1.645 multiplier. They address sampling error under the
PUMS design, not all nonsampling error. No simultaneous or causal coverage is
claimed.

Before mobility inference, the pilot checks full estimates and rounded SDR
standard errors/margins of error for total population and two age groups against
the official DC verification rows. A controlled total can legitimately have zero
variance. The mobility ratio requires valid replicate denominators and a
nondegenerate variance; exceptional cases are not silently converted into
confidence claims.

No fitting, model ranking, simulator integration or new Lean theorem is included.
In particular these standard errors must not be attached to the earlier
state-age Brier comparisons or used to calibrate their perturbation radii.

## Reproduction boundary

The retained aggregate is sufficient to repeat this pilot's estimator calculations.
The optional original-archive route verifies its hash and re-extracts the
aggregate from the same bytes, checking that the retained aggregate matches.
The full original verification CSV and dictionary are referenced by hash; the
verification excerpt preserves the source header and every DC line.

The full official archive is an external reproducibility input, not bundled into
the Git repository. The audit bundle preserves it separately. Hashes protect byte
identity relative to the retained manifest; they do not establish authenticity
against a coordinated rewrite. Extending the pilot requires a separately
specified universe, mappings and validation, not extrapolation from one state.

## Age-specific extension

The [age-profile extension](PUMS_MOBILITY_DC_AGE.md) retains all 15 age bins and
their joint SDR sampling covariance, with exact reconciliation to this pooled
pilot. It does not assume independent age estimates or change this report.
