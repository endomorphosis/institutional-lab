# Independent empirical evidence boundary

This optional, standard-library-only component accepts **independently observed** data and reports unadjusted descriptive summaries. No V-Dem, Archigos or other historical dataset has been downloaded or analyzed. No causal effect, institutional superiority or political refutation is established. Unit tests generate temporary, explicitly synthetic fixtures, never historical evidence.

## Run

From the project root:

```
python empirical/analyze.py observed.csv provenance.json
python -m unittest discover -s empirical/tests -v
```

CSV columns must be exactly this order:

```
country,year,institution,executive_constraints,gdp_per_capita,life_expectancy,leader_transition
```

- `country`: consistent, nonempty country identifier. The importer does not equate names or reconstruct country boundaries.
- `year`: integer 1–9999. Exactly one observation per country-year.
- `institution`: documented, nonempty classification. User-defined labels are retained, not ranked.
- `executive_constraints`: normalized to [0,1], with an explicit documented mapping from the original measure; no assumption that different datasets' scales are interchangeable.
- `gdp_per_capita`: nonnegative, comparable monetary units documented in mapping (e.g. constant-price PPP year).
- `life_expectancy`: nonnegative years, with measurement population documented.
- `leader_transition`: 0 or 1, indicating whether the **documented definition** of transition occurred that year, not a claim that all transitions are comparable.

Blank numeric cells are missing, retained and counted, never converted to zero. Blank identifying columns, duplicate rows, malformed column counts, nonfinite numbers and invalid ranges are rejected. The loader does not detect omitted countries or missing country-years; establish sample coverage separately.

A provenance JSON must contain:

```
{
  "source_url": "https://your-authoritative-source.example/dataset",
  "dataset_version": "actual downloaded release identifier",
  "data_kind": "observed",
  "sha256": "SHA-256 of the exact CSV bytes",
  "variable_mapping": {
    "country": "original variable and country-boundary convention",
    "year": "original variable and observation-period convention",
    "institution": "original variables and documented classification rule",
    "executive_constraints": "original variable, scale and normalization",
    "gdp_per_capita": "original variable, unit and price base",
    "life_expectancy": "original variable and population coverage",
    "leader_transition": "original variable(s), aggregation rule and event definition"
  }
}
```

The URL is recorded, not fetched. A matching hash provides byte integrity, **not** authentication or evidence that a label marked `observed` is true. Review the source and mapping. For merged datasets, retain all component sources, versions and merge code in a supplemental provenance record; do not overwrite them with a misleading single-source claim.

## Output and limitations

JSON reports source/version/hash, data kind, country-year counts, distinct-country counts, nonmissing sample sizes, missingness and unweighted arithmetic means by alphabetically sorted institution label. Groups may have different country composition and durations. These summaries intentionally have no significance tests, causal language or winner selection.

Before substantive empirical estimation:

1. Define the precise claim, target population, exposure, outcome, timing and estimand independently of desired conclusions.
2. Inspect original codebooks and licensing. Separate executive constraints from ceremonial monarchy, and ruler survival from resident welfare.
3. Publish the classification mapping and audit hand-coded exclusions. Preserve failed states, annexations, transitions and departing residents where the estimand requires them; quantify survivor selection.
4. Reconcile country identifiers and boundaries, currency/price bases, coverage, missingness and temporal overlap. Document imputation separately; this loader does none.
5. Address confounding, reverse causation, measurement error, staggered treatment and spillovers with an appropriate identified design. Descriptive group means do not do this.
6. Pre-register robustness and sensitivity analyses, inspect heterogeneous effects and uncertain measurements, and use independent holdouts where appropriate.
7. Keep empirical estimates separate from simulator diagnostics and Lean proofs. Proofs certify their formal statements, not observational identification or prose interpretation.

Potential sources discussed in the originating chat are V-Dem (https://www.v-dem.net/) and Archigos (https://www.rochester.edu/college/faculty/hgoemans/data.htm). These links are starting points, not a claim that a current release has been retrieved, licensed, mapped or verified here.

## Added observed demographic check (v0.11)

`v11/README.md` describes retained official CDC/NCHS aggregate fertility and
period-life-table sources, deterministic extraction and a retrospective temporal
age-profile benchmark. It fits no simulator parameters and does not establish a
causal government effect or an ESS. Run `python empirical/v11/benchmark.py` from
the project root. Its 13 tests run with the existing empirical test discovery.
