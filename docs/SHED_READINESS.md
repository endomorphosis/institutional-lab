# Stable savings readiness can hide changes for individual households

Two annual snapshots may show nearly the same share of adults able
to cover an expense, but that does not make readiness a persistent
individual type. This audit links the same adults in the
[Federal Reserve's 2024 and 2025 SHED files](https://www.federalreserve.gov/consumerscommunities/shed_data.htm).
It uses the published two-wave weights and exact prior-year
links, following the [earlier panel audit](SHED_PANEL.md).

Both waves ask how large an emergency expense a respondent says
their savings could cover right now. The 2025 survey split the top
response category in one form. The primary panel uses only the
2,210 linked respondents asked the original EF7 form at both waves.
The 4,419-person harmonized panel and same-form, no-imputation
frame are sensitivities. The nominal $500 criterion aligns with a
response-band boundary. The $100–499 band instead straddles the
nominal $400 criterion. These are descriptions of survey answers,
not verified balances. [2024 questionnaire](https://www.federalreserve.gov/publications/2025-supplemental-appendixes-report-economic-well-being-us-households-2024-appendix-a.htm)
and [2025 split-form note](https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-savings-investments.htm#fn37).

## A small net change, substantial two-way movement

| Panel frame | $500 old | $500 new | Gained | Lost | Switched either way | Net |
|---|---:|---:|---:|---:|---:|---:|
| Same form (primary) | 69.56% | 69.28% | 6.11% | 6.38% | 12.49% | −0.28 pp |
| Both forms (sensitivity) | 70.35% | 70.71% | 6.90% | 6.54% | 13.44% | +0.36 pp |
| Same form, no imputation | 69.67% | 69.27% | 5.95% | 6.34% | 12.29% | −0.39 pp |

Net is computed before rounding the displayed rates. Direction
depends on the frame; a sizable share switched categories in each.
These are different subsets of the same linked panel, not evidence
that the questionnaire form caused a change.

At $400 the original-form net change can be anywhere from
**−12.04 to +13.21 percentage points** from the observed bands.
At least 4.15% and at most 24.50% switched in the nominal binary
classification. Individual linkage bounds the share able at both
waves to **63.17–76.41%**. The two wave margins alone allow a
much wider **38.84–81.32%** if pooled mass can be paired freely.
Bounds are recordwise completions for each quantity separately;
different extrema need not be jointly attainable. They are not
sampling confidence intervals or an estimate of held balances.

## Validation and use

The [exact archived basis-point release](../empirical/shed_readiness/report.json)
contains only broad denominators and rounded results. Entire frames
are withheld if any supporting coarse pair cell has fewer than 20
unweighted observations. This is a conservative publication rule,
not a formal anonymity or differencing guarantee. No microdata,
IDs, underlying cell counts or exact weights are released. The
independent SQL replay validates the aggregate output and suppression.
[Lean](../lean/ShedReadiness.lean) checks net versus gross switching,
marginal intersection bounds and sums of bounds. It does not check
the survey or estimate actual liquidity.

A model should keep uncertainty about who can fund an expense
separate from a net change in the population's stated readiness.
Two survey answers do not reveal what happened between waves,
whether money arrived by a deadline, or whether anyone could fund
an actual move. No causal effect, national trend, new simulator
world, or calibration parameter is asserted.

```sh
python3 -m empirical.shed_readiness.report --old /path/to/shed2024.zip --new /path/to/shed2025.zip
python3 empirical/shed_readiness/independent.py --old /path/to/shed2024.zip --new /path/to/shed2025.zip --report empirical/shed_readiness/report.json
python3 -m unittest discover -s empirical/tests -p test_shed_readiness.py -v
bash lean/check.sh
```
