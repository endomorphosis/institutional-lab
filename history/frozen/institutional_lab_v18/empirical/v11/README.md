# Observed demographic benchmark, v0.11

Source: CDC, National Center for Health Statistics, National Vital Statistics
System. The original reports and data are available free from the linked agency
pages. Their use here does not imply endorsement by CDC, HHS or the United States
Government. Both reports identify their material as public domain.

## Retained evidence

- `cdc_db571_source.html`: original downloaded HTML for *Births in the United
  States, 2025*, NCHS Data Brief 571, October 2026. Figure 2's data table gives
  final 2024 and 2025 age-specific birth rates in eight five-year age groups.
  [Agency source](https://www.cdc.gov/nchs/products/databriefs/db571.htm).
- `cdc_db535_source.html`: original HTML for Data Brief 535, July 2025. The six
  overlapping 2024 age-group rates independently match the later report.
  [Agency source](https://www.cdc.gov/nchs/products/databriefs/db535.htm).
- `cdc_lifetable_2023_Table01.xlsx`: unmodified, read-only official spreadsheet,
  Table 1, total United States population, all sexes, from *United States Life
  Tables, 2023*, published July 15, 2025. It is a period life table derived from
  observed mortality, not the observed survival history of a birth cohort.
  [Spreadsheet](https://ftp.cdc.gov/pub/Health_Statistics/NCHS/Publications/NVSR/74-06/Table01.xlsx),
  [report and definitions](https://www.cdc.gov/nchs/data/nvsr/nvsr74/nvsr74-06.pdf).

`manifest.json` gives retrieval date, exact source byte counts and SHA-256 hashes,
normalized-file hashes, units and rights information. The CSVs are deterministic
extractions, not manually invented observations. Only public aggregate data are
used. No person-level record, racial category, genetic measurement or government
classification is imported.

## Reproduce

From the project root, with standard Python only:

```sh
python empirical/v11/benchmark.py
python -m unittest discover -s empirical/tests -p test_demographic_v11.py -v
```

The program uses retained bytes without network access. It verifies all source
and normalized hashes, re-extracts the two tables, compares normalized bytes,
checks the six overlapping fertility rates, and recomputes `results.json`.
An explicitly supplied `--output PATH` writes a fresh result. Source changes must
be reviewed and recorded as a new snapshot rather than silently accepted.

## What is evaluated

This small **retrospective temporal holdout** compares two predictions for the
2025 age-specific birth-rate vector, both derived from 2024 data:

1. Retain each age group's 2024 rate.
2. Predict the arithmetic mean of the eight 2024 rates at every age group.

The evaluation equally weights the eight age groups. It is not weighted by their
female populations or by birth counts. The 2024 mean is 39.9875 births per 1,000
females. Mean squared error is 4.38625 for age-profile persistence and
1,285.79265625 for the flat profile, in squared rate units. This is a deliberately
weak age-blind baseline and an illustration of age structure, not a novel
predictive achievement. The evaluation was designed after source retrieval; it
is not prospectively preregistered. There is no significance test, independent
cross-country replication or claim that eight age bins are independent subjects.

The five-year sum of the published rounded rates gives 1.5995 for 2024 and 1.5760
for 2025 births per woman under the period-rate construction. These are not
individual conception probabilities, completed cohort fertility, genetic fitness
or net reproduction ratios. The terminal age-specific rate uses births to women
45 and older over the population ages 45–49, following the source convention.

The life-table check retains original spreadsheet precision and verifies qx/lx/dx,
Lx/Tx and remaining-life-expectancy identities within declared numerical-storage
tolerances. The last row is age 100 and older: its qx=1 refers to that open-ended
interval, not to death with certainty during one year. The survival and fertility
sources have different years and sex coverage; they are not combined to estimate
an R0, net reproduction rate, or population projection.

## Relation to the simulation

**No ABM parameter is fitted by this benchmark.** Its `fitted_abm_parameters` list
is empty. The synthetic viability screen remains a separate simulation design.
A viable synthetic population is not thereby a calibrated human population.

See `docs/DEMOGRAPHIC_EMPIRICAL_BOUNDARIES.md` for the specific model features and
independent observations required before a demographic calibration is defensible.
