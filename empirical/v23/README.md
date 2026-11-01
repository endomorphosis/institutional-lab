# v0.23: emergency-savings capacity, not a migration model

The Federal Reserve's [2024 SHED Table22](https://www.federalreserve.gov/publications/2025-economic-well-being-of-us-households-in-2024-savings-and-investments.htm)
reports adult emergency-savings capacity in five categories. The retained JSON is
an explicitly manual numerical transcription from a successful web-tool read,
**not downloaded HTML or survey microdata**. Direct urllib retrieval returned
`HTTPError HTTP Error 403: Forbidden`; no bypass was attempted. URLs, capture
method, retrieval timestamps, source methods and limitations are retained.

The [survey methods](https://www.federalreserve.gov/publications/2025-economic-well-being-of-us-households-in-2024-description-survey.htm)
describe 12,295 respondents surveyed October18–31,2024, weighting to civilian
noninstitutionalized US adults18+, and potential coverage/nonresponse limitations.
These are adults, not ACS households, CPS16+ workers, or the whole population.

## What is measured and what is assumed

Published category percentages are18,13,10,10,48 (sum99). We do not normalize them.
Each underlying category share is placed in a closed ±0.5-percentage-point
rounding envelope, jointly constrained to sum to one. This rounding convention
is explicit, conservative, and **not a survey confidence interval**. Capacity is
assumed nonnegative, with half-open bins [0,100),[100,500),[500,1000),[1000,2000),
[2000,infinity), in nominal2024 dollars. No distribution within a bin is fitted.

For a threshold, D is the set of bins entirely at/above the threshold; P includes
bins with any possible value at/above it. With individual envelopes [L_i,U_i]:

- lower share = max(sum L_i over D, 1 − sum U_i outside D)
- upper share = min(sum U_i over P, 1 − sum L_i outside P)

These are exact infimum/supremum bounds over the grouped-support rounding model.
The open upper bin has no fabricated ceiling or mean. At zero cost all capacities
pass; at finite costs above2000, none definitely pass and the top bin possibly
passes. Negative, nonfinite, boolean and unsupported threshold inputs fail.

The same page separately reports69% at a500-dollar threshold. This is a
**comparison-only rounded aggregate**, not fitted or used to narrow the main
bounds. The table-only interval68–69.5% is compatible with it; the raw category
sum68% is not forced to match69% exactly. Do not treat this same-source check as
independent external validation.

## Reproduction

From the repository root:

```sh
python empirical/v23/ingest.py --verify
python -m unittest discover -s tests -p test_empirical_exit_capacity.py -v
python -m institutional_lab.empirical_exit_capacity --output runs/exit-capacity.json
```

`ingest.py` defaults to read-only verification: it checks retained manifest
hashes and exact deterministic profile bytes, without rewriting any artifact.
There is no rebuild CLI. Source changes require an explicit separately reviewed
regeneration and new integrity anchor. It does not access the network or
independently re-extract the government page. Coordinated changes to both the
manifest and evidence need an external trusted digest to detect. Hashes establish local snapshot consistency, not government
authentication or transcription accuracy. Tests include an independent exact
box/simplex vertex oracle, monotonicity, boundary/invalid handling and source
reproduction. Scenario thresholds were frozen in `scenario_protocol.json`
before runtime results; they are not measured relocation prices.

## Boundary to institutional comparisons

`capacity_bounds(profile,cost)` describes emergency capacity.
The shipped CLI verifies retained provenance before loading; the pure
`load_capacity_profile` API validates schema only and is available for explicit
custom scenarios, not independent source authentication. The optional
`relocation_scenario_bounds(...,assume_emergency_capacity_transfers=True)` explicitly
assumes this capacity transfers to a savings-only relocation budget. It excludes
borrowing, subsidies, sales and transfers by scenario, not observation. Even
under that transfer, unobserved willingness, legal ability, admission and jointly
allocated destination slots leave actual exit lower bound zero. Owner discipline
also needs *incremental* exits relative to baseline and lost *net* present value;
capacity alone identifies neither. No ACS joint, food balance, migration
propensity, hypothetical polity response or causal regime ranking is calibrated.
Historical failed benchmarks remain unchanged.
