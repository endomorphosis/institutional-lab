# Connecting the ACS baseline to simulation evaluation

## Current readiness finding

The baseline is usable as a **descriptive observation benchmark**, not as a
calibrated exit mechanism. The current `institutional_lab.mobility` module
records successful individual migrations between sites at an abstract tick.
`institutional_lab.evolution` explicitly says its tick is not a human year or
month. Site identity alone does not encode a house, county, state or ACS abroad
classification. Consequently, a direct comparison of migrations/population to
11.7628% would compare different quantities. No current simulator run is claimed
to satisfy the observation contract below.

The isolated evaluator `evaluate.py` supplies the comparison layer, with no
imports from, calls into, or changes to the simulator or defense game. It does
not supply the missing geographic and calendar observation adapter. Accepting a
caller's declaration is not independent verification of that adapter.

## Required observation adapter

Before using this benchmark for a simulator run, independently specify and audit:

1. A mapping from simulation time and ages to calendar time and completed years.
   Include observation times distributed across the year, not merely a
   calendar-year move count. Establish the mapping without tuning to B07001.
2. House IDs nested within counties and states, plus prior-residence geography
   sufficient to implement the ACS abroad definition. A political jurisdiction
   or site is not automatically any one of these geographic units.
3. For every living current resident age one or older at an observation time,
   compare current house with house exactly one year earlier. Return to the
   same house is `same_house`, even after multiple intermediate moves. Count
   people at observation, not migration events or the start population.
4. Include household and group-quarters residents and arrivals in the current
   population. Exclude deaths and people who departed and remain outside it.
   Infants are excluded. Do not fill missing residence histories with nonmoves.
5. Produce the five mutually exclusive categories for each of the 15 source
   age bins. Classify prior abroad residence first; otherwise equal house,
   equal county, equal state, then different state. The classification must
   follow verified geography, not labels chosen to improve benchmark fit.
6. Aggregate inside the simulation environment. Pass only aggregate counts to
   this evaluator; never submit identifiers, individual histories or linked
   microdata. A closed world without an abroad mechanism should disclose that
   structural zero, not silently drop the category or renormalize ACS.

If the model cannot represent this scope, do not assert the contract. Retain the
baseline as context and report incompatibility. A restricted household-only or
adult-only evaluation needs a separately justified matching benchmark; this
all-age evaluator intentionally rejects missing age bins.

## Running the comparison

From the repository root:

```
python -m empirical.residential_mobility.evaluate simulated-observations.json > comparison.json
python -m unittest empirical.tests.test_residential_mobility_evaluation -v
```

Input is a JSON object with exactly three fields:

- `observation_contract`: the exact public `CONTRACT` object in `evaluate.py`.
  It is an explicit scope declaration, not proof the run actually meets it.
- `benchmark_use`: `not_used_for_tuning_declared`, `used_for_tuning` or `unknown`.
  Even the first value cannot establish an independent holdout.
- `counts`: all age labels from `ingest.AGES`, each mapped to nonnegative integer
  counts for `same_house`, `within_county`, `different_county_same_state`,
  `different_state` and `from_abroad`. Every age bin must have positive total.
  No extra pooled total, weights, event counts or person fields are accepted.

The source is reconstructed from hash-verified raw downloads, rather than
trusting editable derived shares. Output includes source and input hashes,
category differences, pooled total variation (TV), and ACS-age-weighted TV.
TV is half the sum of absolute category-share differences and lies in [0, 1].
The standardized metric is the sum of each age bin's TV weighted by its ACS
population share. Unlike the pooled metric it does not reward a coincidentally
matching age mix, or hide opposite discrepancies across age bins through
cancellation. It is still descriptive, not an adjusted causal estimate.

No pass/fail threshold, p-value, likelihood, calibrated parameter, policy effect
or ESS conclusion is produced. Published count MOEs remain in the source
profile; this evaluator does not invent covariances or share uncertainty.
Simulation uncertainty also needs independent repeated runs before interpreting
small differences. A single benchmark match is not predictive validation.

## Avoiding benchmark leakage

Freeze model code, parameters, geography/clock mappings, seeds and observation
rules before examining benchmark discrepancies when claiming prospective
evaluation. Keep a run manifest separately. Repeatedly selecting a model on
these results is tuning even if no optimizer is used. Reserve independent years
or populations for subsequent evaluation and account for their differences.
This national 2024 table alone cannot provide an independent holdout after it
has been used to design or select a model. The tool always reports that held-out
and scientific validation have not been established.

The test that copies source counts deliberately produces zero discrepancy while
leaving both validity flags false. It is a synthetic correctness fixture, not a
simulator result. Another fixture changes only age mix and demonstrates why
pooled and age-standardized comparisons should be reported together.

## Source boundaries

See [README.md](README.md) and retained `manifest.json` for original Census URLs,
coverage, definitions, count margins of error and retrieval integrity. No new
external data were fetched for this evaluation layer. No political motive,
institutional exposure, moving cost or causal counterfactual is observed here.
