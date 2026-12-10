# Medicare Part D: plan turnover, active choice, and owner exposure

Could a jurisdiction record large turnover without correspondingly large
resident-initiated competitive exit? This transfers a measurement test from
subsidized drug-plan enrollment, not an estimated behavioral parameter for
jurisdictions. The earlier [Marketplace renewal audit](CMS_DEFAULT_CHOICE.md)
uses descriptive aggregates relative to a cross-walked default; this benchmark
uses a different population and an estimated discontinuity relative to the
incumbent plan. Do not pool the two.

## Published evidence

The [July 6, 2023 author manuscript](https://zarekcb.github.io/PartDDefaults_Web.pdf#page=41)
of Brot-Goldberg, Layton, Vabson and Wang
([AER publication](https://doi.org/10.1257/aer.20210013)) reports a local
comparison in Medicare Part D's Low-Income Subsidy segment. Section 2 and
Section 4 distinguish automatic enrollment into an incumbent plan from actual
market exit. In this experiment a previously benchmark plan can cease to be
premium-free while remaining available. For beneficiaries in the automatic
enrollment group, crossing the subsidy cutoff changes the default from the
incumbent to another randomly chosen benchmark plan. Beneficiaries can opt out;
this threshold contrast is not a literal experimental coin flip of the rule
for each person, and losing benchmark status also changes the price of keeping
the plan. The main regressions use a restricted bid window and region-year
fixed effects. The manuscript addresses price sensitivity and the separate
de minimis rule; this replay does not validate their identification assumptions.

Table 2 reports December-to-January **plan** changes. Among 460,729
observations the printed regression estimates are:

| Outcome | Estimate, percentage points | SE, points | Control average |
|---|---:|---:|---:|
| Any plan switch | 96.0 | 0.1 | 0.6% |
| Active switch | 2.4 | 0.1 | 0.6% |
| Active switch to a benchmark plan | 2.0 | 0.1 | 0.4% |
| Passive reassignment | 93.6 | 0.1 | 0.0% |

Active benchmark switches are a subset, not a third additive mechanism. At
printed precision active plus passive equals the overall estimate, and 2.4
divided by 96.0 is exactly 1/40. The remaining 39/40 is the passive component.
These are ratios of regression coefficients, not percentages of treated
people, counts, or a decomposition of latent motives. Assuming nearest
thousandth rounding and exact additivity before rounding, the closure of the
active ratio is [47/1920, 49/1920] (about 2.45% to 2.55%). The extremes take
opposite rounding endpoints for active and passive, which leave their sum
unchanged and satisfy the printed total. This is just an arithmetic rounding
range, not a statistical interval; disjoint outcomes do not justify assuming
independent regression estimates.

[Table 5](https://zarekcb.github.io/PartDDefaults_Web.pdf#page=44) uses the later
December endpoint and a separately defined active-choice outcome, not the
January active-switch partition. Its Panel A reports 95.5 points for a plan
change and 5.0 for active choice. In Panel B, the estimate on the worst-fit
interaction is +0.2 points (SE 0.2) for changing plan and +1.5 (SE 0.2) for active
choice; the respective main estimates are 95.5 and 4.7. Their fitted point sums
are 95.7 and 6.2 in the worst-fit group, not sample means. A person can have made
an active choice by December without having switched from their prior plan.
There is no subtraction across these columns or across Tables 2 and 5 to infer
passive switching, passivity persistence, or a welfare loss.

## Synthetic routing and Lean boundary

Scale the **printed** January coefficient split to illustrative weights in a
toy cohort of 1,000: 24 active moves, 936 passive moves, and, by construction,
40 unchanged. These are not 1,000 study observations or predicted treatment
rates. Each destination is a different plan, which can retain the original
owner or be operated by a different owner. The two extreme feasible ledgers
produce the same 960 plan changes but zero versus 960 owner changes. Even fixing
owner changes at 480, all 24 active moves can be within the same owner or all
24 can cross owners. Nothing in the input tables tells us which issuer routes
the real people could have taken. The toy routes do not implement CMS's rules.

[Lean 4](../lean/PartdReassignment.lean) checks that for nonnegative integer
cell counts, with total moves M, active moves A and external-owner moves E,
the active external cell X is attainable exactly when
`max(0,A+E-M) <= X <= min(A,E)`. It checks both extremes and the fixed-E
nonidentification. Under an explicitly hypothetical one-unit-per-member
retained billing rule, owner loss counts external moves, not all plan moves.
Neither the proof nor the synthetic ledger establishes actual issuer revenue,
menu capacity, quality selection, geographic migration, welfare or any
institutional ranking.

For a fair exit-discipline test, separate resident choice, forced/default
routing and actual completed departure; measure owner or treasury exposure
from its own ledger. A default could transfer residents and affect revenues
without revealing their preferences; conversely, an active choice could
change services without changing who collects revenue. Apply the same
measurement to competing and centralized jurisdictions. A real plan-owner
crosswalk and linked billing receipts would be prerequisites to calibrating
owner exposure. No society model defaults, regime results, or comparative
benchmarks were changed.

## Reproduce

```sh
curl -fL https://zarekcb.github.io/PartDDefaults_Web.pdf -o /tmp/partd.pdf
python -m empirical.partd_reassignment.replay --pdf /tmp/partd.pdf --output /tmp/partd.json
cmp /tmp/partd.json empirical/partd_reassignment/report.json
PARTD_REASSIGNMENT_PDF=/tmp/partd.pdf python -m unittest discover -s empirical/tests -p test_partd_reassignment.py -v
```

The optional raw route requires Poppler's `pdftotext` and verifies the PDF
size and SHA-256 before extraction. Without `--pdf`, the entry point replays
the frozen published rows. It never substitutes a new source vintage or
requests beneficiary microdata.
