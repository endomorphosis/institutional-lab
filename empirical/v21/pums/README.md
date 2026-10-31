# ACS 2024 public-use household roster and income joint

This is an **observed, housing-weighted public-use roster-size estimate**, not an exact uncensored physical-population census or a person-weighted population ledger. It supplies measured household-size/income association without assuming independence.

## Results and estimand separation

| Measure | Family | Nonfamily | All households |
|---|---:|---:|---:|
| Occupied sample records | 883,675 | 464,733 | 1,348,408 |
| Sum WGTP | 84,968,788 | 47,768,357 | 132,737,145 |
| Sum NP × WGTP, roster slots | 266,289,185 | 59,664,258 | 325,953,443 |
| Sample records with NP >= 7 | 17,338 | 284 | 17,622 |
| WGTP-weighted mean NP, NP >= 7 | 7.803909482 | 9.042188239 | 7.824007058 |

The official PUMS verification file reports **331,722,429 person-weighted residents of housing units**. The roster-slot difference is **−5,768,986**. It is not missing group quarters, a missing ZIP part, or a population amount to insert into the 7+ tail. The extracted occupied-household total agrees with the official PUMS control exactly and with ACS B11016 within one household. Family/nonfamily B11016 totals are 84,966,539/47,770,607. NP×WGTP and person weights are different estimands.

Applying the measured family 7+ mean to B11016's size bins implies 266,309,618.57 roster slots, not B11002's 271,976,359 family-household residents. Forcing that residual entirely into the tail would imply 10.756688609 residents per 7+ family household. That is a residual-closure diagnostic, not the observed PUMS tail mean.

## Inputs and transformation

The [official access page](https://www.census.gov/programs-surveys/acs/microdata/access/2024.html) links the [national housing ZIP](https://www2.census.gov/programs-surveys/acs/data/pums/2024/1-Year/csv_hus.zip). It was fetched unauthenticated on 2026-10-31 after a successful size check: **251,500,587 bytes**, HTTP Last-Modified **2025-12-04 12:00:06 GMT**, SHA256 `8281008e53de98f0ef81e7a2ee5a8725991dda1ecfd2713ead73246425e515d0`.

The extraction streams both `psam_husa.csv` and `psam_husb.csv`, without retaining individual-record extracts. Include RT=H, TYPEHUGQ=1, NP>0, WGTP>0, and the 50 states plus DC. Puerto Rico is absent from the national ZIP and explicitly excluded. Family is HHT in {1,2,3}; nonfamily is {4,5,6,7}. HHT2 is checked but not substituted for HHT. NP is roster size, WGTP household weight, and a resident-slot sum is NP×WGTP. The [data dictionary](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/data_dict/PUMS_Data_Dictionary_2024.txt) defines these codes and the NP support 0–20.

Income is `HINCP * ADJINC / 1000000`; all occupied records have ADJINC=1015250. The 16 bins use ACS B19001 cutpoints: 10k,15k,20k,25k,30k,35k,40k,45k,50k,60k,75k,100k,125k,150k,200k. Bounds are lower-inclusive/upper-exclusive; the lowest and highest bins are open. All 625 negative-income sample households (56,664 WGTP) remain in the lowest bin. Missing occupied HINCP records: zero; missing values cause a failed extraction, never a silent drop. Income rounding in public microdata and additional sampling mean these bin estimates need not equal the full-summary product.

`acs2024_pums_household_size.json` contains:

- `by_type_size_income`: 640 cells, type × exact public NP 1–20 × income bin; includes zero cells.
- `by_type_sizebin_income`: 224 cells, same except NP>=7 collapsed together; actual roster slots retained.
- `by_size_and_type`: 40 marginal cells and seven-plus conditional histograms in `summary`.
- Source/document/member SHA256s, field/filter/transform definitions, official verification checks, and B11016/B19001 comparisons.

Every cell retains unweighted sample households, sum WGTP, and sum NP×WGTP. The exact joint sums to both coarser joints and all reported margins. PUMS income-bin estimates differ from full ACS B19001 by −2.3319% to +1.6705%; no discrepancy is silently calibrated away. These observed joints do not identify an institutional treatment effect, transition hazard, or within-bin income distribution.

## Weighting, confidentiality and uncertainty

The [2024 ACS accuracy document, pp.17–19](https://www2.census.gov/programs-surveys/acs/tech_docs/accuracy/ACS_Accuracy_of_Data_2024.pdf) explains individual person-weight adjustments and household weights linked to householders, rather than one common final weight for every resident. The [PUMS user guide, pp.10–12](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/2024ACS_PUMS_User_Guide.pdf) directs household versus person analyses to the corresponding weight and confirms DC inclusion/PR separation.

PUMS is a further ACS subsample. Its [accuracy document, pp.1,3–4,7–9](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/accuracy/2024AccuracyPUMS.pdf) documents further processing, disclosure avoidance including weight perturbation, and separate person/unit weighting adjustments. Consequently the joint is public-use evidence, not raw confidential ground truth. The nonfamily 7+ tail has only 284 sample households and about 6.97% of its household weight at NP=20. The dictionary does not label NP as top-coded, but these artifacts make **no claim about an exact uncensored tail beyond public support**.

No confidence interval or standard error is calculated. WGTP1–80 remain available only in the external ZIP, not the release derivative. Official controls' published uncertainty is not repurposed as uncertainty for the new joint. The PUMS guide's successive-difference replication design would be needed for a defensible new uncertainty calculation.

## Verification and reproduction boundary

`pums_manifest.json` pins retained local artifacts and records the external raw input; it does not self-hash. Hashes prove **local snapshot integrity, not a Census digital signature**. Official [record-count](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/estimates/pums_record_count_24.csv) and [estimate-verification](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/estimates/pums_estimates_24.csv) CSVs are retained unchanged. Extracted records 827,133 + 804,836 match official counts; weighted total housing units 146,740,964, occupied 132,737,145 and vacant 14,003,819 match exactly.

Offline verification from this directory:

```sh
python verify.py
python -O verify.py
```

Python API: `verify_source_artifacts(pums_directory_or_v21_directory)` raises `ValueError` on failed checks and returns counts plus the cross-weight discrepancy on success.

The **raw 251 MB ZIP is not included in the release**. Offline verification of retained aggregates works without it; offline re-extraction does not. Obtain the exact pinned public ZIP separately, verify its hash, then from this directory run:

```sh
python extract_household_size.py --source-zip /path/to/csv_hus.zip \
  --acs-dir ../raw --output-dir /path/to/reextracted --verification-dir .
```

This requires Python, pandas and numpy (versions recorded in the derivative). The extractor refuses `-O/-OO` to prevent assertion-based source checks from being disabled. The retained ACS national slices must match the parent source manifest. Raw-byte re-extraction is deterministic for the recorded inputs/software; do not regenerate the pinned manifest merely to make a modified result pass.
