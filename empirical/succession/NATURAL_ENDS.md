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

## A living-child screen is not an eligibility roster

The archival child slots provide a narrower descriptive check. For each natural-death terminal row, use the source's living flag and subtract the oldest marked child's birth year from the terminal calendar year. The 20 flags sum to the archived living-child count for every row; all marked living slots have a birth year. The screen includes daughters and sons and does not impose any legal test. It uses calendar-year differences, not exact birthdays, verified ages, or survival at the specific opening instant.

Out of 453 natural-death endings, 220 had a living child marked with a year difference of at least 17, 210 with at least 18, and 200 with at least 19. At the 18 screen, 56 of 154 label-0 endings and 154 of 299 label-1 endings qualify. Of the 210 qualifying endings, 189 also have a successor coded as close family; this does not identify which relative took office. Two qualifying oldest birth years are tied, so these data cannot establish unique birth order even within the listed children. Meanwhile 76 of the 138 endings with no recorded living child still have a close-family successor. The broad family outcome is plainly not a proxy for direct-child transfer.

These checks do not validate child linkage to the named successor, local residence, sex-specific rights, maturity law, legitimacy, willingness to accept, or completeness of the biographies. In particular, 189 is the size of an intersection of two archival screens, not a count of eldest-child handovers or an unconditional historical upper bound on such handovers. The [derived extract](../../validation/succession_child_support/child_support.csv) omits names and reports only annual summaries by source reign ID. Reproduce with `python3 -m empirical.succession.child_support`; the same command with `--source-tsv bloodisthicker_data.tab` regenerates the extract, and `python3 -m validation.succession_child_support.independent_review bloodisthicker_data.tab` verifies its rows and counts independently.

## What the two linked flags identify under an explicit assumption

`SuccessionChildLinkage.identified_set` in [Lean](../../lean/SuccessionRetention.lean) models one hidden handover identity per recorded terminal row. Assume that a target handover, in which the oldest screened direct child actually succeeds, must have both an affirmative family successor code and a recorded living child passing the age screen. Either identity remains possible in each jointly flagged row; this information model imposes no cross-reign consistency restrictions. Under exactly this contract, every target count from zero through the jointly flagged count is feasible; neither flag forces a positive count.

The age-18 fixture has 189 jointly affirmative rows, 165 family-only rows, 21 child-screen-only rows and 78 neither. Completions of the same observed flags can therefore assign zero or 189 target handovers. This is a sharp result for the projection, not an unconditional historical bound. Missing biographies, annual timing disagreements, or a different eligibility rule can invalidate the measurement implication. Run `python3 -m validation.succession_child_support.linkage_review` to compare the Lean fixture with the archived extracts and enumerate small row assignments.

## Candidate identity: how far can annual succession links take us?

A [conservative linkage screen](../../validation/succession_link_screen/report.json) takes the next archival order in the same polity only when that accession is observed in the same calendar year as the natural-death ending and is not an interregnum. Of 453 endings, 412 satisfy that gate. It does not skip interregna, assume a missing order, or infer continuity across years. Six links disagree between the outgoing successor-family and incoming predecessor-family codes. Of the 410 links with a successor birth year, 226 share a birth year with at least one recorded living child. Four satisfy that equality even though the outgoing record codes the successor as not close family.

The stricter screen requires the successor's recorded birth year to match the unique earliest birth year among the recorded living children, a terminal-year difference of at least 18, and close family coded in both directions. **88** records pass (18 under terminal label 0 and 70 under label 1). This is a list of cases to validate against genealogies, not 88 verified eldest-child handovers, a lower bound, or a substitute for the Lean projection above. Same-year observations do not settle exact chronology or distinguish namesakes, people sharing a birth year, and composite reigns. Failed screens likewise are not proof that the successor was not a child.

Reproduce with `python3 -m empirical.succession.link_screen` (add `--source-tsv bloodisthicker_data.tab` to regenerate the names-free extract). Independently recount the conditions with `python3 -m validation.succession_link_screen.independent_review bloodisthicker_data.tab`.

### A polity row is not an independent person-to-person succession

Among those 88 strict screen passes, all 88 archival `id_monarch` pairs differ, but grouping by both recorded display names, both birth years, and the transition year gives only **80** signatures. Five repeated signatures cover 13 polity rows. Two repeated groups include both archival succession labels; among all 80 signatures there are 14 label-0-only, 64 label-1-only and two mixed groups. Do not assign a mixed group to either label or treat the 80 as verified unique transitions. This is a duplicate sensitivity diagnostic, not a corrected case count; exact signatures can miss aliases or join different people.

The 1564 Ferdinand I → Maximilian II signature occurs in Austria, Bohemia and Hungary. The [Schönbrunn Group's Habsburg history](https://www.habsburger.net/en/chapter/ferdinand-i-founder-austrian-habsburg-monarchy) independently describes these crowns passing to Ferdinand's eldest son as part of the division of his territories. The related polity observations remain institutionally meaningful, but should not be presented as independent human succession events. This one sourced example does not validate the other signatures or the screen generally.

Reproduce with `python3 -m empirical.succession.link_dependence bloodisthicker_data.tab` ([report](../../validation/succession_link_dependence/report.json)) and verify independently with `python3 -m validation.succession_link_dependence.independent_review bloodisthicker_data.tab`.
