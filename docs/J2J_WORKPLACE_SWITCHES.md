# From one state's job to another, not from one state's home to another

The [home–work benchmark](LODES_WORKPLACE_LINKS.md) measures a stock of
job links. This companion measures a different event, workers switching
between main jobs attributed to different states. The two directions need
not have the same ordering. Neither data product measures the joint shift
in home, work and taxable receipts used in the
[receipt-overlap proof](WORKPLACE_RECEIPT_OVERLAP.md).

## Directly observed public counts

Use the Census [R2026Q3 J2JOD release](https://lehd.ces.census.gov/data/j2j/R2026Q3/),
schema V4.14.0, selecting 2024 Q1–Q4 in the state, all industries and worker
groups, unadjusted, combined state/local/private ownership files. The
origin is the old job and destination is the new job. `EE` counts hires
following a separation without observed nonemployment; `AQHire` counts
hires after a brief nonemployment spell. In this diagnostic a switch is
the sum of these two categories. Their corresponding stable-to-stable
counts are kept as subsets, not added again. This excludes employment
outside the relevant coverage and gaps not classified as a job-to-job
hire. See [Census J2J concepts](https://lehd.ces.census.gov/doc/j2j_101.pdf)
and [the release schema](https://lehd.ces.census.gov/data/schema/V4.14.0/lehd_public_use_schema.html).

| Old job → new job | Continuous / brief nonemployment | Total switches | All origin switches to destination | Partner-state share |
| --- | ---: | ---: | ---: | ---: |
| Washington → Oregon | 14,354 / 6,758 | 21,112 | 360,076 | 5.86% |
| Oregon → Washington | 15,317 / 7,288 | 22,605 | 612,332 | 3.69% |

These are 43,717 bilateral switch events, not 43,717 distinct workers.
The all-origin denominator includes same-state job switches (290,905
into Oregon and 498,193 into Washington) and is taken from the published
national-origin row for each destination. It is not a count of jobs at
risk, a rate among residents, or the total number of hires of all kinds.
Among the bilateral switches, the stable-to-stable subsets were 12,238
(Washington to Oregon, 57.97%) and 13,647 (Oregon to Washington, 60.37%).

Oregon-to-Washington was the larger event direction by 1,493, though
Washington-to-Oregon was a greater share of all job switches into its
destination. Separately, Washington-home/Oregon-work was the larger
LODES home–work stock direction. This comparison does **not** say that
home and work were jointly observed: the first side of the arrow is an
old workplace in J2JOD and a home in LODES. Different covered jobs,
timing and construction preclude dividing one by the other to obtain
turnover, or reading the difference as an estimated residential response.

## Reproduction and scope

Use the two published all-demographics `_d_f_gs_n_oslp_u.csv.gz` files
from the [Oregon directory](https://lehd.ces.census.gov/data/j2j/R2026Q3/or/j2jod/)
and [Washington directory](https://lehd.ces.census.gov/data/j2j/R2026Q3/wa/j2jod/).
Their release metadata identify R2026Q3 and schema 4.14.0. The script pins
SHA-256 of the downloaded gzip bytes, checks all required selected cells,
and only accepts estimates with Census status 1. Each bilateral cell
appears in both files; the script compares counts across the two copies
before using each once. It reads published all-origin totals rather than
reconstructing them by adding partially observed or independently protected
state cells. An independent gzip/awk pass checked all selected counts.

```sh
python -m empirical.j2j_work_flows.or_wa /path/to/downloads
python -m unittest discover -s empirical/tests -p test_j2j_or_wa.py
```

[Retained report](../empirical/j2j_work_flows/or_wa_2024_report.json).
Useful as a descriptive work-to-work validation target by route and
separation class. It does not identify residential moves, retention of an
existing cross-border job, policy-induced switch hazards, who lost both
links, fiscal effects, or a ranking of regimes. No fitted parameter,
new Lean theorem or default engine change.

The [stability transfer audit](J2J_STABLE_TRANSFER.md) separates the
continuous/brief-nonemployment mix from stable-to-stable rates and
compares nested Q1–Q2 forecasts on Q3–Q4 using these same frozen rows.
