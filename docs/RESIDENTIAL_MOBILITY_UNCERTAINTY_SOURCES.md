# Sampling-uncertainty source readiness

Checked 2026-11-17. **No compatible replicate source was established for the
existing 2022–2024 ACS 1-year B07001 panel.** The recent perturbation bounds must
remain declared sensitivity scenarios, not confidence intervals.

## Verified package mismatch

Census describes its public Variance Replicate Estimate (VRE) package as selected
**5-year** detailed tables, with 80 replicate estimates. Its 2024 release is for
**2020–2024**, not the 2024 single-year product.
[Product description](https://www.census.gov/programs-surveys/acs/data/variance-tables.html),
[2024 release](https://www.census.gov/programs-surveys/acs/data/variance-tables/2024.html).

The official table-list CSV is retained unmodified under
`empirical/residential_mobility/uncertainty_sources/`, with source URL, byte count,
SHA-256 and a dated availability record. It lists 134 distinct table IDs.
**B07001 is absent.** The listed B07 mobility tables are B07003 and B07003PR,
which stratify by sex, not the existing age-specific B07001 design.
[Official table list](https://www2.census.gov/programs-surveys/acs/replicate_estimates/2024/documentation/5-year/VRE_TABLE_LIST_2024.csv).

Thus this package has both a period mismatch and a table mismatch. It cannot
supply drop-in covariance for the current benchmark. This finding is limited
to the inspected package; it does not establish universal data unavailability.

## Replicates are not extra outcome observations

Official VRE documentation explains that replicates support derived statistics,
including ratios and proportions, with covariance accounted for. It also warns
that replicate estimates can be negative or zero and have no independent
substantive interpretation. Special handling is required for zero/controlled
estimates and undefined ratios. Do not feed them to the current strict
nonnegative-count importer as ordinary observed populations, or clip negative
replicates and call the result official uncertainty.
[Technical documentation, pp. 3–4 and later exceptions](https://www2.census.gov/programs-surveys/acs/replicate_estimates/2024/documentation/5-year/2020-2024_Variance_Replicate_Table_Documentation.pdf).

## PUMS is an alternative design, not a patch

The 2024 **1-year** PUMS has 80 replicate weights per record. But PUMS is an
additional subsample with disclosure processing; Census explicitly expects
its estimates to differ from published full-sample ACS tables. Its geographic
detail is limited, and replicate weights may be negative. A PUMS-based analysis
would need its own universe, category/geography mapping, weight handling and
validation. It must not attach PUMS variances to the existing table estimates
as though they came from the same estimator. Sampling standard errors also do
not cover all nonsampling errors.
[PUMS accuracy documentation, pp. 1, 4, 12–14](https://www2.census.gov/programs-surveys/acs/tech_docs/pums/accuracy/2024AccuracyPUMS.pdf).

## Next defensible steps

1. Keep existing sensitivity radii explicitly uncalibrated.
2. For an actual uncertainty benchmark, establish a separate PUMS-compatible
   estimand and reproduce published PUMS verification estimates before fitting.
   Audit whether the desired mobility categories are identifiable; do not
   assume an exact B07001 reconstruction.
3. Alternatively, design a separate five-year B07003 benchmark with its different
   population/time aggregation. That does not validate the one-year age model.
4. Specify whether uncertainty is conditional on fixed predictions or includes
   fitting and population weights. Do not assume replicate indices across
   different releases create valid cross-year dependence.

These are implementation requirements and proposed designs, not completed data
analysis. Only the table-list metadata were downloaded in this pass. No PUMS
records, VRE values, new fitted coefficients, uncertainty estimates, simulator
defaults or Lean statements were added.

## Reproduce the retained availability check

From repository root:

```python
import csv, hashlib, io, json
from pathlib import Path
p = Path("empirical/residential_mobility/uncertainty_sources")
raw = (p / "VRE_TABLE_LIST_2024.csv").read_bytes()
record = json.loads((p / "availability.json").read_text())
assert len(raw) == record["bytes"]
assert hashlib.sha256(raw).hexdigest() == record["sha256"]
rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
ids = {row["TBLID"] for row in rows}
assert len(rows) == len(ids) == record["listed_table_count"] == 134
assert ("B07001" in ids) == record["requested_table_listed"] == False
assert [row for row in rows if row["TBLID"].startswith("B07")] == record["listed_mobility_tables"]
```
