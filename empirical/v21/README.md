# Frozen v21 official-source inputs

## Immediate facts and limits

* Census **Vintage 2024** July 2023 → July 2024: population 336,806,231→340,110,988; births 3,605,563; deaths 3,086,925; net international migration 2,786,119; national domestic migration and residual both 0. This is a shared-source accounting identity, **not independent predictive validation**.
* ACS 2024: 132,737,146 households; 331,722,429 household residents; 8,388,561 group-quarters residents. ACS total 340,110,990 differs from PEP by 2; preserve both estimates.
* B11002 person totals and B11016 household-size bins use **different weights**. Their combined 7+ tail occupancies are effective mass-closure parameters, not observed physical household-size means. The2024 Accuracy document, weighting section, describes the two sets of weights.
* ACS 2024 median household income: $81,604 (90% MOE $128); Gini 0.4809 (MOE0.0006). B19001 counts 16 household-income brackets. B23025 describes reference-week status among people 16+, not household earnings or annual employment spells.
* Final calendar 2023 CDC ASFRs, ages 10–14 through 45–49: 0.2,13.1,57.7,91.0,94.3,54.3,12.5,1.1 births/1,000 females. The 45–49 numerator includes 45+ births. These rounded calendar rates cannot directly validate July-to-July Census components or identify individual histories.

## Reproduction and loader contract

```sh
python empirical/v21/ingest.py
python -m unittest discover -s tests -p test_empirical_v21_sources.py
```

Default rebuilding is offline and uses only the retained, hash-pinned source bytes. `ingest.py` exports:

* `verify_sources(root)` → manifest; checks every retained raw and PDF-text-extraction checksum.
* `load_household_targets(root)` → full fixture; numerical model inputs in `calibration_targets`.
* `load_economic_targets(root)` → full fixture; `income` and `employment` model sections.
* `load_migration_components(root)` → four rows, ordered by ending year 2021…2024. Last row covers July 2023 → July 2024.
* `load_fertility_2023(root)` → published calendar 2023 age-specific rates and caveats.
* `load_demography_profile_2023(v20_root,v21_root)` → existing `DemographyProfile` with verified v20 population and life tables for 2023 plus the new published 2023 ASFR. Population vintage remains 2024; agency denominator/time mismatches stay explicit, and no rates are tuned.

Each loader also rebuilds and compares the derived JSON, rejecting stale or modified targets. `build_targets(root)` returns all four rebuilt fixtures; `write_targets(root)` saves them. No fitted values enter source tables.

### What is actually retained

Nine ACS tables only: B01001,B11001,B11002,B11016,B26001,B19001,B19013,B19083,B23025. Each `.national.dat` is the **byte-exact original header plus GEO_ID 0100000US row**, not the complete multi-geography download. Selected table-shell rows preserve official labels, hierarchy, units/types and universes. The manifest separately records full original-file and retained-excerpt SHA256 hashes and byte lengths. The complete original files were downloaded and checked during preparation but remain outside this release. Other explored relationship and gross-mobility tables are research-only, not consumed by v21.

Small PEP CSV, PEP definitions/methodology PDFs, the CDC natality report, and the ACS Accuracy PDF are retained completely. The CDC text excerpt is mechanically extracted from printed pages 14–16 using `pdftotext -layout`; source PDF and excerpt are both hash-pinned. `fetch_sources.py` optionally checks the complete originals again and reproduces every excerpt:

```sh
python empirical/v21/fetch_sources.py --check-upstream
# or with already downloaded originals, without network:
python empirical/v21/fetch_sources.py --original-directory /path/to/raw
```

Upstream changes fail closed rather than silently revising the baseline. Credential-free official summary-file downloads work; the Census API returned an HTML `Missing Key` response and was not used. No keys were sought or scraped.

The optional `derivative_references` records link the separately owned PUMS manifest and 640-cell joint aggregate. The aggregate verifier checks these two retained-byte hashes but does **not** replace `pums.verify.verify_source_artifacts`, which the caller must invoke for PUMS proof and arithmetic checks. The PUMS national ZIP is deliberately external and is not represented as retained or re-extracted by the aggregate-source checker.

## Time, measurement and calibration boundaries

PEP national residents include the50 states and DC, not residents of Puerto Rico. Net international migration includes more than foreign-born arrivals: see retained methodology. This source establishes total NIM but not a separately observed age-sex NIM schedule. ACS moved-from-abroad estimates are gross mobility among current residents age 1+; they are not substitutes for net migration.

ACS 1-year statistics represent interviews across 2024; they are not July 1 microstates.2024 ACS controls use Vintage 2024 population estimates, whose NIM methodology changed. Year-to-year2023/2024 ACS differences may reflect both substantive changes and population-control changes; see the [official 2024 comparison note](https://www.census.gov/content/dam/Census/programs-surveys/acs/tech-doc/user-notes/2024-acs-1-year-research-note.pdf). This note was read through the web tool; its local download returned403 and is not represented as a retained PDF.

The ACS uses housing-unit weights for household/family statistics and person weights for person statistics. The weights agree for the householder but need not for other residents. Exact marginal matching therefore does not establish a jointly observed micro-population. The7+ tail is open; within-tail distribution, ages, kinship, income-labor coupling and household transitions remain underidentified. Family-household residents include nonrelatives, unlike family-member totals. Group quarters must not be silently assigned to households.

ACS income is for the 12 months preceding each interview, inflation-adjusted to 2024 dollars. The lowest bracket includes losses/zero; a positive-support distribution is an explicit restriction. The top bracket has no finite upper bound. Median/Gini checks use other statistics from the **same survey**, not an independent experiment or holdout population. ACS MOEs are 90% sampling margins; dependent estimates and controlled totals require care. Controlled-MOE sentinel −555555555 is retained as `raw_moe`, mapped to `moe90:null` and `moe_status:controlled`, never to zero uncertainty.

2023 CDC ASFRs have their own published denominator vintage; applying them to rebased Vintage 2024 female exposures changes implied births. A 50/50 mixture of calendar 2023 and 2024 schedules is only an approximate annual-period bridge, not an observed July-to-July schedule. Census births/deaths can be used as explicit calibration controls or a discrepancy check, not mislabeled independent validation of that approximation.

## Source identifiers and licensing

Every source URL and exact cell/field label is in `manifest.json` or the fixture `tables` objects. PEP fields are `POPESTIMATE2023/2024`, `BIRTHS2024`, `DEATHS2024`, `INTERNATIONALMIG2024`, `DOMESTICMIG2024`, `RESIDUAL2024` for the `SUMLEV=010,STATE=00` row. Dates are defined in the retained file-layout PDF.

These agency-produced statistical tables are US federal government works/public-domain data in the United States (17 USC 105). This is not a blanket license to agency logos or third-party images, and no agency endorsement is claimed. Attribute Census/CDC, release/table, year/vintage and exact URL. Reuse has no credential requirement for these retained public downloads. No private microdata or personal identifiers were acquired.

## Integer household-composition templates

[Finite household templates](../../docs/INTEGER_HOUSEHOLD_TEMPLATES.md) apportion
the validated type × reported-size × income joint into an exact requested number
of whole household descriptors. They retain finite-size and marginal errors,
without inventing individual attributes or changing the integrated engine.
