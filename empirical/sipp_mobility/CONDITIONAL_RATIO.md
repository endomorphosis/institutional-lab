# Selected-domain SIPP ratio and exact centering sensitivity

This follow-on resolves the **numerical consequence** of the preceding join
findings without pretending they were absent. It computes a descriptive ratio
on the intersection of the two pinned public-use files and two conditional
Fay-BRR quadratic dispersions. It does **not** certify a population standard
error, confidence interval, unconditional mobility rate, or missing-at-random
assumption. Prior QA reports remain frozen, including their null estimates.

## Domain and source decisions

The unit is a person, keyed by SSUID/PNUM, not a person-month. The reference year
is 2022 in the 2023 release, using all four contributing panels. A person must
have a matched December record, be at least 18 in December, be domestic and in
frame with household status 1–4 in December, and have all twelve monthly records
meeting those residence/frame/status conditions. February–December must have
valid edited TMOVER and allocation flags. The numerator is at least two of those
eleven months with TMOVER 2–7. January's flag is excluded. This is a selected
complete-record domain, not all adults, January adults, all moves, or all people
ever present during the year. Edited flags are not treated as independently
reported events; multiple moves within a month are not counted separately.

The 29 unmatched primary December records are **excluded by the intersection
definition**, not supplied with imaginary zero replicate weights. Fresh primary
collapse and archive-key replay establish that all 29 have zero primary weight.
Consequently their exclusion leaves the primary weighted complete-record
numerator and denominator exactly unchanged. This is a statement about the
point statistic only; it says nothing about their unavailable replicate weights.
One of them has a complete history, so raw complete-record counts differ by one.

[The official guide](https://www2.census.gov/programs-surveys/sipp/tech-documentation/methodology/2023_SIPP_Users_Guide_AUG26.pdf)
recommends December weights for annual estimates (p.162). Its variance formula
uses 240 replicates, Fay coefficient 0.5, and deviations from the full-sample
estimate; its Stata/Python examples merge matched records and use WPFINWGT for
the point statistic (pp.157–159). We therefore retain exact primary-weight
centering as the main arithmetic convention. REPWGT0 centering is an explicitly
separate sensitivity calculation, not a silent replacement. These general
instructions do not establish that our completeness restriction yields an
unbiased population mobility estimate or that weights repair item editing,
attrition, suppressed records, or domestic-history selection.

## Exact calculation and assumptions

For each matched complete person let y be the repeat-flag indicator. For
j=1,…,240, set r_j = sum(w_j y)/sum(w_j), recomputing the denominator in each
replicate. Let p use primary December WPFINWGT and r_0 use REPWGT0. We report

- Q(p) = sum((r_j − p)²)/60;
- Q(r_0) = sum((r_j − r_0)²)/60;
- Q(p) − Q(r_0) = 4[(p − r_0)² − 2(p − r_0)(mean(r_j) − r_0)].

These are exact rational computations with a strictly positive denominator
required for every replicate. They are not centered at the replicate mean.
Calling Q(p) an estimated design variance would additionally assume that this
fixed observed intersection/domain and the release's replication procedure
support that inferential target. We do not establish that assumption here;
`population_standard_error` and `population_confidence_interval` remain null.
No finite-population interpretation of weighted totals is needed for the
reported arithmetic identities.

The frozen audit bounded each matched base-weight difference by epsilon. If
there are a repeat people and b other complete people, success mass can differ
by at most a*epsilon and failure mass by at most b*epsilon. Independent extremal
mass perturbations give the conservative ratio interval

    [max(0,N−aε)/(max(0,N−aε)+F+bε),
     (N+aε)/(N+aε+max(0,F−bε))].

Here N and F are REPWGT0 success and failure masses. This is an outer numerical
perturbation envelope, not a sampling interval, a sharp person-level bound, or
an assumption about Census rounding. Zero possible total mass is rejected.
The observed primary point must lie inside this interval. No rule for six-digit
rounding is inferred from the small discrepancy.

## Retained results

The intersection contains 39,484 December people; 32,006 satisfy the complete
adult domain, with 281 repeat-flag people. The original complete domain has
32,007 people; the excluded additional person has zero primary weight.

| Computation | Value (rounded display) |
|---|---:|
| Primary-weight point ratio p | 0.009163973833768928 |
| Replicate-base point ratio r_0 | 0.009163973833784594 |
| p − r_0 | −1.5666423368520075 × 10⁻¹⁴ |
| Primary-centered Q(p) | 7.68347113500368 × 10⁻⁷ |
| Replicate-base-centered Q(r_0) | 7.683471134980813 × 10⁻⁷ |
| Q(p) − Q(r_0) | 2.2866872245420908 × 10⁻¹⁸ |

The point ratio is about 0.9164% **within this selected weighted domain**.
The observed primary-versus-base difference is negligible numerically here,
not proof that base-weight substitution is generally valid. The exact envelope
and all 240 replicate ratios are retained in the report. No standard-error or
confidence-interval interpretation is attached to the quadratic values.

## Reproduction and limits

Run `python3 -m empirical.sipp_mobility.conditional_ratio PRIMARY_DIR REPLICATE_DIR`.
The primary records and all replicate archive keys are freshly read and checked;
all source hashes must match. The 241 exact weighted aggregate pairs are reused
from the frozen independently reconstructed `sipp_replicate_join` receipt, whose
hash is pinned. The report records that dependency explicitly. Neither microdata
nor person keys are retained. CI tests check exact centering, ratio denominators,
scale invariance, empty-domain rejection, precision serialization, and replay
of all retained arithmetic. Full raw-source replay is separate from ordinary CI.
Exact fractions are strings; `value` is only a floating display. Large exact
variance denominators are serialized without changing process-wide integer
conversion limits.

The small numerical effect of the base-weight discrepancy does not validate
selection, edited move definitions, survey inference, or model calibration.
This is neither a held-out test nor evidence about feasible institutional exit.
