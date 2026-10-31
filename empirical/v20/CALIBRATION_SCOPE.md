# v0.20 calibration scope and limits

This is a **separate empirically anchored, deterministic expected-cohort demographic component** and an optional **three-coefficient descriptive fertility-rate calibration**. It is not calibration of the integrated society ABM. National U.S. population/period selection is provisional pending the user's target choice.

## What is anchored, fitted, or assumed?

`source_manifest.json` records exact primary-source snapshots, normalized hashes, definitions, rights and data exposure. `PARAMETER_REGISTRY.json` separates `anchored`, `estimated`, `assumed` and `unidentified`; its status definitions are part of the scientific contract.

- **Anchored:** Census Vintage 2024 July 1 population estimates; sex-specific NCHS 2023/2024 period life tables; rounded 2024/2025 age-specific live-birth rates; approximately `1000/2045` female births from the rounded national 2024 sex ratio. These are official estimates/derived statistics, not error-free observations of every modeled event.
- **Estimated:** `log_scale`, `linear`, `quadratic` in a bounded log-quadratic age-intensity curve, fitted on six 2024 reporting bins spanning ages 15–44. Coefficients describe the profile; they do not identify preferences, biology, resources, institutions, or genes.
- **Assumed:** smooth curve form/bounds, squared-error loss and population-proxy weights; closed migration; fixed period rates; uniform within-year initial ages; constant mortality force within each closed age interval; exponential 100+ tail with mean `e100`; midpoint births and numerical age interpolation.
- **Unidentified:** the historical ABM's mating, care, food/cash, behavioral, political, genetic, and cultural mechanisms. No source data are mapped to ethnic or genetic categories, and no human-group behavioral parameters are estimated.

## Observation contract

Fertility inputs are **live-birth count intensity per female-year**, not conception probability, per-pair probability, offspring reaching maturity, or a Bernoulli event probability. Source female/male categories supply statistical denominators, not an assignment of individual gestational capacity or gender identity. The engine does not create mating or child-marriage mechanisms.

The fitter averages its continuous curve over month-midpoint ages with fixed 2024 July female-population weights. Those weights are a declared proxy, **not exact NCHS person-year denominators**. The six interior bins enter fitting; the 10–14 and 45–49 edge bins remain direct table forcing in an optional fitted profile. The oldest reported fertility bin includes births at ages 45+ in its numerator but uses ages 45–49 in its denominator. Allocating that intensity to the 45–49 exposure bin is an aggregate reporting proxy, not inference of the mother's individual age. Fertility outside these reporting denominators is not separately modeled.

A closed interval `qx` is converted to constant force `-log(1-qx)`; newborn and birthday exposure are handled within substeps. The open 100+ life-table `qx=1` means eventual death over an open interval, **not certain death within one year**. The assumed tail uses hazard `1/e100`. Knowing `e100` does not identify that tail's shape. In particular, constant-force infant mortality does not recover real within-infancy timing.

## Calendar versus period scenarios

Initialization is July 1 of the selected population-profile year. Twelve months under 2024 rates therefore represents a **July 2024 to July 2025 fixed-period, no-migration scenario**, not the observed calendar-2024 birth/death totals and not an official 2025 population prediction. Counts may be fractional because they are expected population masses. Applying 2024 final rates retrospectively does not constitute a forecast made in July 2024.

The retained 2023 population is revised Vintage 2024. It is not an unrevised historical information set. Loading a complete profile requires compatible population, mortality and fertility years; the existence of a 2025 fertility evaluation table does not imply a complete 2025 simulation profile.

## Evaluation and failure reporting

2025 fertility was already examined in the prior v11 work. Its comparison is **retrospective temporal assessment**, never pristine unseen or prospectively preregistered validation. The fixed alternatives are the fitted curve, 2024 age-profile persistence, and a 2024 weighted flat mean. Report all discrepancies and whether the curve loses to persistence; do not choose a preferred outcome after seeing scores. Default simulation forcing remains the empirical table, not the winning fitted model.

Matching input schedules is verification of the rate/exposure implementation, not independent prediction. Source checksum/extraction checks and life-table identities verify provenance/arithmetic. Stock balance verifies population accounting. Numerical convergence measures discretization error. None of these validates the whole society, causal governmental effects, or an ESS.

Local full rank and conditioning of the fit's sensitivity matrix are useful diagnostics conditional on its assumed form and weights. They do not prove global identification, causal identification, or biological realism. Multiple mechanisms could yield the same aggregate profile.

## Uncertainty and release gate

No empirical 95% confidence interval is provided. Source rounding, revisions, registration/population estimation, rate mismatch, structural approximation and future shocks are not estimated by repeated deterministic runs. The life-table radix is not an independent observed sample; six age bins are not six independent subjects. Numerical resolution checks must not be presented as empirical uncertainty bounds. Rounding sensitivity for the sex ratio is an assumption-based range, not a statistical confidence interval.

Release requires reproducible source ingestion, explicit units and unsupported-year failures, verified birthday/newborn/open-tail accounting, nonnegative finite valid inputs, source-to-runtime traceability, frozen fit/evaluation separation, and disclosure of unfavorable results. Historical simulation defaults and engines remain unchanged. The supported statement is **“a bounded U.S. demographic component with sourced schedules and an optional fitted age-rate curve”**, not “an empirically validated high-fidelity human society model.”

## Serialized profile integrity is not empirical authentication

Generated profile JSON includes a canonical `payload_sha256` checksum over its numerical inputs, fitted coefficients and provenance payload. A matching checksum detects accidental changes relative to that seal; it is **not a digital signature, trusted-source authentication, or evidence that supplied coefficients were estimated**. JSON loading does not reread the original agency files. Its source descriptions remain assertions, even when its payload seal verifies. Unsealed manually supplied profiles remain explicitly unverified. Directory loading separately checks retained file bytes against the declared source manifest; these checks establish internal consistency, not cryptographic authentication of an agency. Exported profiles and reports must not share mutable nested references with the running profile.
