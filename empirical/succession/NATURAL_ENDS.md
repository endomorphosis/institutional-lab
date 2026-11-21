# What follows a recorded natural-death vacancy?

The opt-in [engine vacancy rule](VACANCY_POLICY.md) gives the oldest eligible local adult child priority after death. To check which empirical target the historical source actually supports, this diagnostic joins the same [27-polity archival panel](RULER_RECORDS.md) to the source's generic `successor_closefamily` and `naturaldeath` fields. It uses terminal rows only. The [codebook](https://dataverse.harvard.edu/api/access/datafile/3876330) counts accidents and illness as natural deaths, meaning nonpolitical deaths for its purposes. The comparison is with two recorded deposition indicators, not with a single asserted true cause.

| Recorded terminal codes | Completed reigns | Successor coded as close family |
| --- | ---: | ---: |
| Natural death | 453 | 354 / 453 (78.1%) |
| Deposition in both codings | 88 | 39 / 88 (44.3%) |
| Deposition in authors' coding only | 98 | 50 / 98 (51.0%) |
| Deposition in Dynasties of the World only | 1 | 0 / 1 |
| Neither natural death nor deposition in either coding | 69 | 44 / 69 (63.8%) |

The natural-death and deposition indicators do not overlap in this extract. The neither-coded row must not be renamed “natural death” or assigned a specific other cause. Fourteen reigns with no terminal record and eighteen interregna are not in this table. No incomplete reign is coded as a non-event.

Among the 453 natural-death endings, a successor is coded close family in **97 of 154 (63.0%)** under archival terminal primogeniture label 0 and **257 of 299 (86.0%)** under label 1. These are descriptive frequencies conditional on the recorded terminal event and last-year label, not an accession-cohort incidence, causal comparison, proof of the enacted legal rule, or modern baseline. Conditioning on how a reign ended can introduce selection. The close-family category is broader than children and does not prove age, birth order, residence, eligibility, or whether a candidate chose to stay. Conversely, a successor not coded as close family does not distinguish the absence of an eligible heir from a choice to pass one over. The safe simulator target is broad successor kinship by terminal-event type in this panel, not a probability of eldest-child succession.

Reproduce the [report](../../validation/succession_natural_ends/report.json) with `python3 -m empirical.succession.natural_ends`. To regenerate the extraction, pass `--source-tsv bloodisthicker_data.tab` with the same SHA-256-pinned [archival TSV](https://dataverse.harvard.edu/api/access/datafile/3876331) used for the ruler records. Run `python3 -m validation.succession_natural_ends.independent_review bloodisthicker_data.tab` to verify the extracted rows and all reported cells via SQL.

## How much of the historical contrast has local support?

Using only those 453 natural-death endings, compare labels within the same polity and, where possible, the same fixed terminal calendar period. Strata without both labels do not contribute. Within a stratum, take the close-family share under label 1 minus label 0; weight the difference by `n0*n1/(n0+n1)`. This targets the subset with local overlap, not the entire panel. The pooled difference is +23.0 percentage points.

| Shared strata | Natural-death endings retained | Polities retained | Weighted gap | Drop-one-polity range |
| --- | ---: | ---: | ---: | ---: |
| Polity | 219 | 10 | +22.5 pp | +15.5 to +27.3 pp |
| Polity × 100 years | 42 | 9 | +35.9 pp | +25.3 to +51.0 pp |
| Polity × 50 years | 16 | 4 | +39.1 pp | +12.5 to +70.6 pp |
| Polity × 25 years | 0 | 0 | Not estimable | Not estimable |

The larger differences in narrower windows come from sharply smaller, different sets of reigns. No 25-year bin contains both labels in the same polity's recorded natural-death cases. These deletion ranges are sensitivity checks, not confidence intervals, and conditioning on recorded natural death may induce selection. Do not use a narrower estimate as tighter calibration or equate the terminal label with a contemporaneous legal assignment.

Reproduce with `python3 -m empirical.succession.natural_overlap` ([report](../../validation/succession_natural_overlap/report.json)). Independently check raw counts and weights with `python3 -m validation.succession_natural_overlap.independent_review bloodisthicker_data.tab`.
