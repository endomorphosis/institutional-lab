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

## Independent-replicate summary

`ensemble.py` summarizes **already-compatible aggregate observations** from at
least two identically configured simulation replicates. It does not generate
runs, fit parameters, loosen the national coverage gate, or make the current
household-only integrated engine compatible with ACS. Synthetic test fixtures
are software tests, not calibrated society-model output.

```sh
python -m empirical.residential_mobility.ensemble replicate-observations.json > ensemble-summary.json
python -m unittest empirical.tests.test_residential_mobility_ensemble -v
```

The input must contain exactly `manifest` and `replicates`. `manifest` contains
exactly these four fields:

- `model_artifact_sha256`: lowercase 64-hex SHA256 of a retained, frozen model
  source artifact. This is **not** a Git SHA1 commit identifier. Record how the
  artifact was produced and retain its bytes outside this aggregate input.
- `configuration_sha256`: lowercase SHA256 of the shared run configuration
  artifact, excluding the per-run random seed.
- `observation_design_sha256`: lowercase SHA256 of the shared calendar,
  geography and observation-design artifact.
- `replicate_design`: exactly `independent_identically_configured_declared`.

`replicates` is a JSON list of at least two objects, each with exactly `seed`
(a unique nonnegative integer, not a boolean) and `observation` (the exact input
object accepted by `evaluate.py`, described above). All runs must declare the
same `benchmark_use`. Do not mix parameter settings, time mappings, observation
designs, or tuning roles into one ensemble. No free-form metadata, person records,
or per-run overriding configuration fields are accepted. Repeated identical
aggregate outcomes are allowed: a deterministic model can produce them.

For every category share (pooled and within each age bin), each age-bin TV,
pooled TV and ACS-age-weighted TV, output reports the equal-replicate mean,
sample standard deviation using denominator R-1, minimum, maximum, and
`conditional_monte_carlo_se = sample_sd / sqrt(R)`. Here **R is the number of
runs**, never the number of people, monthly waves, migration events or recurring
person-observations. Runs receive equal weight even if their observed population
sizes differ. Mean run TV is not TV of pooled counts or of the mean distribution;
these nonlinear quantities answer different questions.

The Monte Carlo SE estimates simulation-average variability **only conditional
on genuinely independent, identically configured runs**. Distinct seeds do not
prove independent random streams, and submitted hashes are declarations, not
verification that files existed or were frozen before benchmark inspection.
The report keeps those statuses explicit, retains each observation payload hash
and the verified ACS evidence hashes, and rejects reference changes across runs.
A run's person-observation count is retained as a diagnostic, not an effective
independent sample size. No bootstrap of persons/months is performed.

No ACS survey uncertainty, design effects, model structural uncertainty, causal
identification, confidence intervals, p-values, pass/fail decision or empirical
holdout is supplied. More runs reduce conditional simulation noise, not bias or
missing mechanisms. Zero between-run variation does not establish certainty or
accuracy. Repeatedly selecting configurations against this benchmark remains
tuning. Both scientific-validity and held-out-validation flags remain false.
