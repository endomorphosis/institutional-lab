# Weight readiness and selected-cohort sensitivity

## Why this is not yet a population estimate

The official [2023 SIPP guide, sections 7.2–7.3](https://www2.census.gov/programs-surveys/sipp/tech-documentation/methodology/2023_SIPP_Users_Guide_AUG26.pdf)
recommends December `WPFINWGT` for calendar-year analyses. Released weights
combine overlapping panels and use calibration adjustments. Variance estimation
uses 240 Fay BRR replicates with perturbation 0.5, hence a multiplier 1/60 on
squared replicate-estimate deviations. The [replicate dictionary](https://www2.census.gov/programs-surveys/sipp/data/datasets/2023/rw2023_dictionary.txt)
identifies `REPWGT0` with `WPFINWGT` and lists `REPWGT1`–`REPWGT240` with
person/month keys.

Those instructions do not make our previous wave-one-only, January-adult
selection an all-panel December population estimate. A January-domain study may
be possible, but it requires an explicitly justified target and domain design,
not multiplying a selected numerator by weights or scaling wave one to match
national totals. This increment does **not** assert such studies are impossible;
it records that this analysis has not established one. Replicate data were not
acquired/joined, so no standard error or confidence interval is computed. The
existence of an official formula is not a substitute for validating its inputs.

## Executable readiness audit

`python3 -m empirical.sipp_mobility.readiness /external/source-directory`
uses the same pinned primary ZIP/schema/dictionary as the preceding ingestion.
The refactored `read_records` generator adds selected fields while preserving
source verification, complete header and row-width checks. The old ingestion
report is reproduced unchanged. No source files or person records enter git.

The weight audit includes **all** released panels, collapses to one December
record per `(SSUID, PNUM)`, rejects duplicate December people and negative or
nonfinite weights, and sums decimal weights exactly as rationals. It does not
sum the twelve repeated monthly weights. These are file-composition checks,
not new national totals. The reused source manifest's `wave: 1` describes the
previous analysis; explicit output scope fields distinguish this all-panel
weight audit from the wave-one outcome analysis.

| Panel | December people | Positive December weight |
|---|---:|---:|
| 2020 | 6,778 | 6,773 |
| 2021 | 6,154 | 6,151 |
| 2022 | 13,724 | 13,715 |
| 2023 | 12,857 | 12,845 |

The exact weight sums are in `validation/sipp_weight_readiness/report.json`.
They demonstrate why retaining just panel 2023 is not the same released sample
as combining all panels. No ad hoc panel inflation is applied.

## Exact binary-completion sensitivity, not survey uncertainty

For each of the same 10,060 baseline adults, let `a` be observed flagged months,
`b` observed flag opportunities, and `u=11-b`. The indicator of at least two
flagged months has minimum `1[a>=2]` and maximum `1[a+u>=2]` over independent
binary completions. All-zero/all-one fills attain the endpoints; summing gives
sharp bounds **in this explicit completion model**. No random missingness
assumption or normal approximation is used.

There are 32 suppressed/unobserved flag opportunities across seven people.
The resulting repeat count is between 71 and 78, with shares 71/10060 and
78/10060. The earlier complete-history ratio 71/10053 uses a different denominator.
No claim is made that every suppressed flag denotes a truly missing domestic
move: NIU or out-of-frame intervals may have no defined TMOVER outcome. Completing
them is a hypothetical extension of the binary measure, not recovering an
undefined survey value. Likewise these bounds do not cover people absent from
the release, incorrect edited values, multiple within-month events, or population
sampling error. They must not be advertised as confidence intervals or sharp
bounds for actual moves, full residence histories or institutional exit.

## Same-person definition comparison

Among 10,053 people complete for both measures, 9,978 meet neither repeat
criterion, 71 meet both, four meet only the residence-ID criterion, and zero
meet only the mover-flag criterion. Seven are excluded from this comparison.
This paired table is more informative than subtracting unrelated marginal
rates. It shows that dropping incompletes and choosing a definition are distinct
decisions; neither is repaired by adding sampling weights. Editing and residence
semantics remain as documented in `INGEST.md`.

Tests exhaustively enumerate short binary completions and check exact weights,
person collapse, duplicate rejection, empty denominators and missingness.
Independent real-file reconstruction verifies the retained aggregates. This is
an unweighted selected-cohort sensitivity result and a weight-readiness audit,
not a calibrated model, new holdout test, national inference or causal result.
