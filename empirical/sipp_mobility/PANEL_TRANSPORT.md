# Transport to the next SIPP incoming panel

The 2023 release's selected, all-panel 2022 cohort supplied a frozen
joint-pair multiplier. Does that multiplier describe the **next incoming
panel**, without fitting its repeat or joint-pair outcomes? This is a
retrospective cross-release transport check, not a prospective holdout or a
population-level validation.

The [2024 Census release page](https://www.census.gov/data/datasets/2024/demo/sipp/2024-data.html)
provides the official pipe-delimited primary file and schema. The
[2024 SIPP Users' Guide](https://www2.census.gov/programs-surveys/sipp/tech-documentation/methodology/2024_SIPP_Users_Guide.pdf)
documents the staggered overlapping panels, 2023 reference year and incoming
2024 Wave 1 (Sections 1.5 and 3.4), edited mover codes (Section 4.1.11),
and December weighting (Chapter 7). The 2023 and 2024 files contain continuing
panels, so simply comparing the full releases would share identifiers. Here
only SPANEL=2024 and SWAVE=1 enters the target. Its raw sample-unit IDs and
person keys were checked against the **entire** prior release, and actual
continuing-panel overlap was checked as a positive control. These public IDs
are panel scoped; their disjointness verifies separation by released sample
units/people keys, not impossible overlap of underlying people or addresses,
nor independent sampling designs.

We reuse the previous selected adult definition: domestic, in-frame December
age at least 18 and household status 1–4; all 12 months must be present and
valid on the domestic/frame/status conditions; all 11 February–December
transitions must carry interpretable edited mover and allocation codes.
January is excluded; its Wave 1 mover flag is not comparably observed.
TMOVER 2–7 flags a move month and code 1 a nonmoving month. These are edited
signals (including allocations), not counts of actual moves or institutional
exit. One exact December primary person weight (WPFINWGT) is taken per complete
history. The source multiplier comes from the 2022 matched complete
domain; prior audit found unmatched primary December records carried no
primary weight. The 2023 target uses only primary records, without a replicate
join. The incoming panel's published weights are used for selected-cohort
weighted summaries, not to claim that this panel estimates a national level.

The model uses the target's own eleven monthly marginal rates q_i as nuisance
inputs, transparently. It does **not** estimate its multiplier M from target
data. Training M is the exact realized value from the hash-pinned lag-pair
receipt. Transport predicts joint rate M q_i q_j and the same two-point count
law as [PROPENSITY_COUNTS.md](PROPENSITY_COUNTS.md), with A=M or 0 and
P(A=M)=1/M. The code rejects infeasible probabilities. The comparison uses the
target observed pooled pair sum, repeat-share and any-share absolute errors
and lag by lag residuals; monthly independence sets M=1. Matching the mean
by construction is not a success criterion. Changing target joint outcomes at
fixed marginal rates cannot affect the prediction.

## Results

The 11,632 incoming person keys cover 5,033 public sample units. Neither
identifier level overlaps the older release. Continuing panels matched
20,891 older person keys and 9,324 sample-unit IDs. After excluding 2,249
people outside the December adult domain and 73 with incomplete histories,
9,310 remain. The observed pair multiplier was 1.5321 instead of the frozen
2.2466. The latter overpredicts pooled pair incidence by about 47%.

| Metric | Observed | Monthly independent | Frozen multiplier |
|---|---:|---:|---:|
| Sum of joint probabilities over 55 calendar pairs | .00660258 | .00430956 | .00968188 |
| Weighted any flagged month | 9.1972% | 9.3930% | 8.8991% |
| Weighted two or more flagged months | .5713% | .4092% | .8615% |

Monthly independence was closer in absolute error on all three displayed
metrics, although it also misses observed repeat and pair incidence. The
frozen model overpredicts seven of ten lag means, including adjacent pairs
(three raw joint occurrences); it underpredicts lags 2, 3 and 9. Raw
supports are sparse and differ by lag. No significance claim is made.

## Interpretation

Year, sample composition and interview wave differ jointly between training
(all panels in 2022) and target (incoming Wave 1 in 2023); this design cannot
separate them. Within-cohort selection, recall/editing, response and weighting
can all matter. Conditioning on target marginal rates also makes this a
conditional check, not a forecast of target movers. No design-based variance,
population rejection, causal effect, or feasible-exit interpretation follows.

Reproduce with `python3 -m empirical.sipp_mobility.panel_transport OLD_PRIMARY_DIR NEW_PRIMARY_DIR`.
The two target input downloads and their SHA256 digests are recorded in the
report; the old primary source is pinned by the existing ingest manifest.
No respondent records or IDs are serialized. The tracked report includes exact
count probabilities, all lag summaries and aggregate key-audit counts.

The next incoming release is checked separately in
[PANEL_TRANSPORT_2025.md](PANEL_TRANSPORT_2025.md).
