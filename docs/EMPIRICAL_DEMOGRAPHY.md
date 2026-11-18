# Empirically anchored demography — software 0.20.0

This is a **separate deterministic expected-cohort component**, not an empirical
calibration of `IntegratedSocietyWorld` or any historical society ABM. The starter
population is **provisional U.S. national**, pending a target-population/time choice.
Historical model defaults, immutable evidence and study guards remain unchanged.

## Run offline from this checkout

```sh
# Table rates are the default; explicit path makes the data dependency clear.
python -m institutional_lab.cli empirical-demography \
  --profile empirical/v20 --months 12 \
  --profile-output runs/demography-input.json --output runs/demography.json

# Opt in to the retained descriptive age-rate curve; no fitting occurs here.
python -m institutional_lab.cli empirical-demography \
  --profile empirical/v20/fitted_profile.json --months 12 \
  --output runs/fitted-demography.json

# Replay exported inputs at a finer numerical resolution.
python -m institutional_lab.cli empirical-demography \
  --profile runs/demography-input.json --steps-per-year 48 \
  --output runs/demography-48.json
```

After installation, `institutional-lab` can replace `python -m institutional_lab.cli`.
The installed wheel contains the runtime and CLI, **not the empirical source tree**.
Supply a source directory or serialized profile explicitly when outside the checkout.
No command above downloads data, retrains a fit, launches a historical study or
changes society-engine configuration.

| Option | Contract |
|---|---|
| `--profile PATH` | Source-data directory or profile JSON. Defaults to `empirical/v20` **relative to the working directory**, using table rates. A fitted profile must be selected explicitly. |
| `--year YEAR` | Directory selection, default 2024; requires complete population/mortality/fertility inputs. With JSON, an explicit year must match the stored profile year. |
| `--months N` | Integer 0–1200, default 12. Zero checks initialization and emits a zero-transition report; longer scenarios do not gain predictive validity. |
| `--steps-per-year N` | 12, 24, 48 or 96; default 12. Numerical resolution, not stochastic replication or an empirical confidence level. |
| `--profile-output PATH` | Save applied inputs, provenance, optional fit coefficients and canonical payload checksum. |
| `--output PATH` | Save the full JSON report; without it, print JSON to stdout. Parent directories are created. |

Output files must be distinct, must not overwrite the input profile, and must be
outside an input source directory. Existing output files elsewhere are replaced.
Invalid, incomplete, missing or checksum-mismatched inputs fail rather than silently
falling back to synthetic defaults. The retained workspace supports a complete 2024
profile; 2023 population/mortality and 2025 fertility alone are not complete profiles.

## What the report means

Initialization is **July 1 of the profile year**. Twelve months with 2024 inputs is
a **July 2024 → July 2025 fixed-period, no-migration scenario**, not observed
calendar-2024 births/deaths, a real-time July-2024 forecast, or an official projection.
Expected masses can be fractional. Rates do not change in response to future shocks.
Each reported month is exactly **1/12 year** (substeps are `1/steps_per_year`
years), not an actual calendar-day calculation; February, leap years and differing
month lengths do not change exposure durations. Calendar dates label the reference
population/scenario, not a day-count convention.

The report includes aggregate and age/source-sex counts, person-year exposures,
deaths, births by reporting age bin, monthly cumulative history, stock-balance
residuals, applied fit parameters, provenance, verification status and explicit
evidence/assumption/limitation lists. `profile_payload_sha256` links the report to
the serialized input payload; `software_version` identifies the runtime release.

- **Directory input:** verifies retained source and normalized bytes against their
  declared manifest before reading schedules. Byte consistency is not agency
  authentication. Independent re-extraction checks are available below.
- **JSON input:** verifies its payload seal when present but does **not** reread
  agency sources. Reports distinguish `source_asserted_not_reverified` from
  original-byte verification. Unsealed supplied profiles remain unverified.
  A checksum does not authenticate a source or prove that supplied coefficients
  were actually estimated; inspect their provenance.

## Observations versus assumptions

Inputs are Census Vintage 2024 July population **estimates**, NCHS sex-specific
period life-table `qx`/`e100`, and rounded live births per 1,000 females per year.
Life-table radix is not initial population or an independent observed sample.
Source sex categories are statistical denominators, not individual gestational
capacity, gender identity, mating rules or ethnic/genetic classes.

Birth rates become **count intensity per female-year**, not conception or per-pair
probabilities. The 45+ numerator over ages 45–49 denominator is retained as an
aggregate reporting proxy. Closed-age mortality uses constant force
`-log(1-qx)`; the 100+ open interval uses the explicit exponential-tail assumption
`1/e100`, **not** certain death in one year. Initial ages are uniform subannual
midpoint masses; birthday segments split exposure/rates, and midpoint newborns
receive half-step mortality. Constant-force infant timing is an approximation.
The newborn female fraction `1000/2045` derives from a rounded national sex ratio,
not exact sex-specific birth counts.

No food, starvation, cash, pairing, cultural, genetic or institutional causal
channels are included. Applying old demographic/resource gates to these marginal
schedules would change the observation contract and may double-count mortality;
such coupling is unsupported, not silently enabled.

## Optional fit: retain the unfavorable result

The bounded three-coefficient log-quadratic curve is trained only on six **2024**
interior age-rate bins spanning ages 15–44. The observation operator uses fixed
2024 July female-population proxy weights and twelve midpoint ages/year; these
are not exact NCHS person-year denominators. Edge bins remain empirical forcing.
The runtime evaluates continuous interior rates along aging cohorts, so its
dynamic birth totals need not equal the fitter's static bin averages.

**2025 was already inspected.** The retained comparison is retrospective temporal
assessment, not pristine holdout or prospective preregistration:

| Fixed comparison | Weighted RMSE, births per 1,000 female-years |
|---|---:|
| Fitted curve | 4.054813 |
| 2024 age-profile persistence | 2.413679 |
| 2024 weighted flat mean | 32.400226 |

**The curve fails the persistence comparison.** No post-assessment tuning or
selection is implied; default forcing remains the empirical table. Coefficients
are descriptive conditional estimates, not identified human biological, social
or political mechanisms. Full-rank local sensitivity and synthetic recovery do
not establish causal identification. No empirical confidence intervals are claimed.

## Verify without a new society study

```sh
# Verify source bytes and deterministic normalized extraction; read-only by default.
python -m empirical.v20.source_data
python -m unittest discover -s tests -p 'test*demograph*.py' -v
python -m unittest discover -s tests -p 'test_empirical_v20_sources.py' -v

# Reproduce bounded numerical checks; refreshes acceptance.json, not historical trials.
python -m validation.empirical_demography.run_acceptance
```

The [numerical acceptance report](../validation/empirical_demography/acceptance.json)
compares 12/24/48/96 steps for table and fitted inputs, checks stock balance, retains
the unfavorable retrospective result, and stresses `e100` at ×0.75/1/1.25. That
tail range is **arbitrary assumption sensitivity**, not empirical uncertainty or
alternative calibrated models. Convergence and conservation are implementation
verification, not predictive accuracy or whole-society validation. Full repository
verification remains `make check`; focused demographic tests do not replace it.

## Traceability

- [Source manifest, definitions, hashes and attribution](../empirical/v20/source_manifest.json)
- [Anchored/estimated/assumed/unidentified parameter registry](../empirical/v20/PARAMETER_REGISTRY.json)
- [Detailed calibration scope and uncertainty limits](../empirical/v20/CALIBRATION_SCOPE.md)
- [Frozen fit](../empirical/v20/fertility_calibration.json), [retrospective assessment](../empirical/v20/fertility_assessment.json), and [optional fitted profile](../empirical/v20/fitted_profile.json)

The original agency snapshots are retained for reproducibility. Federal-source
attribution does not imply endorsement; see the manifest's rights notes.

## Next gates toward a calibrated society model

1. Select the target geography and time period before expanding calibration.
2. Obtain compatible migration and household/age-relationship evidence; the current
   default closed population and opt-in net/gross scenario forcing do not supply
   a calibrated migration process or household model. See [gross scenario API](gross_international_migration.md).
3. Anchor labor, income and resource units before claiming calibrated economic links.
4. Reconcile demographic events and disjoint cause-specific mortality before coupling
   to resource/conflict mechanisms, avoiding double-counted deaths or births.
5. Reserve genuinely future or uninspected validation data and fix comparisons before
   inspecting outcomes. Behavioral and genetic mechanisms remain unidentified; these
   proposed gates do not imply that suitable evidence is already available.

[Fixed-period replacement](DEMOGRAPHIC_REPLACEMENT.md) combines existing female
mortality and fertility into a separate stationary renewal diagnostic, not an
actual population-growth forecast.
