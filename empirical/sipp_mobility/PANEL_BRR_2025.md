# Sampling sensitivity of the frozen 2025 SIPP primary ranking

This extends the [frozen retrospective point comparison](PANEL_TRANSPORT_2025.md).
It uses the same 7,650 complete adult histories in incoming 2025 Wave 1
(calendar 2024). It does not change candidate multipliers, reselect histories,
or score either secondary outcome. The full estimate is exactly reconstructed
from the original primary December weights and pinned point receipt.

## Paired design and decision rule

Let J be the weighted average of k(k−1)/2, where k counts flagged months in
an eligible history. Let S be the sum of the 55 products of distinct weighted
monthly marginal rates. The primary error for candidate multiplier M is
|J − MS|. Let a=1, b≈1.5321 and c≈2.2466 be the exact frozen candidates in
order. For S>0, b wins strictly if both midpoint margins are positive:

- Against independence: L = J − (a+b)S/2.
- Against the older pooled model: U = (b+c)S/2 − J.

`lean/MobilityMidpoint.lean` proves the ordered-point absolute-distance
equivalence over integers. Exact rational inputs may be put on a common
positive scale. Ties are not wins. This is formal arithmetic, not an
assumption that survey estimates follow a normal distribution.

The [2025 Census SIPP Users’ Guide, §7.2.3, Figure 7-1](https://www2.census.gov/programs-surveys/sipp/tech-documentation/methodology/2025_SIPP_Users_Guide.pdf#page=155)
specifies 240 Fay BRR replicates with k=0.5. Join public December replicate
rows by sample unit, person and month, and check panel/wave. The full
estimate uses the published primary WPFINWGT as in the guide's examples.
The [replicate dictionary](https://www2.census.gov/programs-surveys/sipp/tech-documentation/data-dictionaries/2025/rw2025_dictionary.txt)
describes REPWGT0 as the corresponding final person weight; we audit it
separately and use only REPWGT1 through REPWGT240 for replication. The
dictionary's panel range omits the incoming panel; use the documented
overlapping release panels and check the actual panel/wave pairing.

For each replicate, recompute all 11 monthly rates, their sum of pairwise
products S, and J from that replicate's weights on the same eligible
histories. Both margins use matched perturbations of S and J. Variance
for either margin is the sum of squared deviations from its full estimate
divided by 60. The frozen decision rule uses separate one-sided 97.5%
normal lower limits (a Bonferroni approximate simultaneous 95% lower bound
for the pair). Only two strictly positive limits support separation under
this approximation. Replicate sign counts are diagnostics, not probabilities
or p-values, and the normal approximation is not guaranteed for sparse
move-pair outcomes.

## Results

All 7,650 eligible histories matched exactly one December replicate row.
Another 1,829 incoming December rows matched records outside the eligible
domain, and 11 ineligible primary December records had no replicate row.
No eligible person had a zero weight in the full sample or any replicate.
REPWGT0 differed from primary WPFINWGT in 5,979 eligible rows. The largest
absolute discrepancy was 0.0000005 weight units (half the dictionary's
nominal six-decimal unit); the signed total was −0.0000065 weight units.
The discrepancies are consistent with rounding. The program rejects any
larger discrepancy and never substitutes REPWGT0 for the primary weight.

| Pair-sum margin | Full estimate | Fay BRR SE | Approximate simultaneous lower limit | Negative / tied replicates |
|---|---:|---:|---:|---:|
| Against monthly independence | 0.00183769 | 0.00204436 | −0.00216918 | 7 / 0 |
| Against the older pooled multiplier | 0.00103831 | 0.00208068 | −0.00303974 | 43 / 0 |

The prior incoming model still leads at the full-sample point and in 190
of 240 replicates. Neither lower limit clears zero. The ranking is not
established at the frozen simultaneous threshold. This neither establishes
a tie nor rules out a real advantage over either candidate.

## Limits and reproduction

This checks target-sample sensitivity conditional on the selected incoming
domain and the frozen model multipliers. It does not include uncertainty
in the older estimates, sample redesign, differential nonresponse,
imputation/recall effects, or extrapolation from these edited mobility
flags to political exit, willingness, admission or restraint. It is not
a new holdout, a simulator change, or a blanket national inference.

Place the five URL- and SHA-256-pinned source files from the
[aggregate receipt](../../validation/sipp_panel_brr_2025/report.json) in
one directory. Run `python3 -m empirical.sipp_mobility.panel_brr_2025 INPUT_DIR`.
Receipt rows are exact totals in common integer weight units (full
sample, then each of the 240 Census weights in file order); their columns
are total weight, weight times unordered pair count, and eleven month
flag masses. This permits metric replay without respondent data. Key
joins exist only in memory.

For the separate post-hoc tail shape and allocation-status audit, see
[PANEL_TAIL_2025.md](PANEL_TAIL_2025.md).
