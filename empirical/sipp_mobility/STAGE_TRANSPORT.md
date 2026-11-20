# Does matching entry stage narrow the cross-release gap?

The previous comparison moved a multiplier fitted on **all** 2022 panels
to the 2023 incoming panel. Here we also move an origin multiplier fitted
on the **2022 incoming** panel. This is a retrospective composition
sensitivity follow-up after the target was previously inspected, not a new
holdout or an independently preregistered model. The entry-stage contrast
was specified before calculation for this follow-up; neither origin
multiplier is tuned to improve target scores.

The [2023 SIPP Users' Guide](https://www2.census.gov/programs-surveys/sipp/tech-documentation/methodology/2023_SIPP_Users_Guide_AUG26.pdf)
(Section 1.5 and Figure 1-2) distinguishes interview year, reference year,
and interview wave. We use SPANEL=2023, SWAVE=1 from the 2023 release for
2022, and SPANEL=2024, SWAVE=1 from the 2024 release for 2023. The target,
source definitions and public identifier checks follow [PANEL_TRANSPORT.md](PANEL_TRANSPORT.md).
In each year the selected domestic in-frame adult must have all 12 months
and all 11 usable February–December edited mover and allocation codes.
January is excluded. A flag measures an edited move month, not a count of
actual moves or an institutional exit. We use one exact December WPFINWGT
per complete history, without claiming panel-specific national inference.

## Audits and comparison

The 2022 primary-only all-panel replay exactly reproduces the frozen weighted
count mass, monthly mass, all 55 weighted pair masses and denominators, and
the pooled pair multiplier. It has one more raw complete record: the earlier
match audit identified one unmatched complete record of zero primary weight.
This is weighted, not raw-support, parity. The next-year raw replay reproduces
every frozen target transport output and its ID/domain audit, including zero
incoming matching person or sample-unit IDs and positive continuing-panel
matches (20,891 people and 9,324 units). Public IDs only establish disjointness
in the released keys, not latent person/address or survey-design independence.

Both models use the target's observed monthly marginals q_i as nuisance
inputs. Their only difference is the origin M: pooled or incoming-only.
They use the same two-point model (A=0 or M, with positive probability 1/M)
and predict pair rates M q_i q_j. Independence sets M=1. No target pair,
repeat, or lag outcomes are used to refit either M. Counts, pooled-pair,
any/repeat absolute errors, and signed lag residuals are exact. The target
mean matches by construction. This is not a forecast of marginal rates.

## Results

The 2022 incoming complete domain has 10,190 people. The frozen multipliers
are 2.246606 (pooled origin) and 1.560343 (incoming origin), while the
2023 incoming target's descriptive multiplier is 1.532077. The signed
decomposition is exact in the report (rounded here):

`M_pooled − M_target = (M_pooled − M_incoming) + (M_incoming − M_target)`

`0.714530 = 0.686264 + 0.028266`

The first term is 96.04% of the original signed gap. This means the pooled
versus incoming difference **within the 2022 release** accounts arithmetically
for most of the transport gap here, not that wave or cohort caused 96% of it.

| Target metric | Observed | Independence | Pooled origin | Incoming origin |
|---|---:|---:|---:|---:|
| Sum of joint probabilities over 55 calendar pairs | .00660258 | .00430956 | .00968188 | .00672439 |
| Weighted any flagged month | 9.1972% | 9.3930% | 8.8991% | 9.1670% |
| Weighted two or more flagged months | .5713% | .4092% | .8615% | .6201% |

Incoming origin is closer in absolute error than either alternative on all
three reported metrics. That does not establish broader predictive advantage
or exact lag fit: separate lag residuals are retained, and some lag groups
contain only a few raw pairs.

## Limits and reproduction

All stage differences are arithmetic contrasts across distinct selected
groups. Entry wave, changing survey cohorts, calendar year, coverage,
composition and editing remain confounded. Matching entry stage does not
identify a wave effect, remove all composition differences, or imply a
causal result. There is no sampling interval, p-value, population-rejection,
causal, or feasible-exit claim.

Run `python3 -m empirical.sipp_mobility.stage_transport OLD_PRIMARY_DIR NEW_PRIMARY_DIR`.
The older primary release and newer archive/schema are hash-pinned by the
existing ingestion code, and both published benchmark receipts are checked by
hash before reading microdata. No individual rows or IDs enter the report.
