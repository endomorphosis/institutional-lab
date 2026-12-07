# Does stated emergency borrowing predict next year's reported help?

This descriptive audit follows the same survey respondents over time,
rather than treating a contemporaneous response as if it were known in
advance. It uses the official [Federal Reserve SHED files and codebooks](https://www.federalreserve.gov/consumerscommunities/shed_data.htm).
The analysis cohort is 4,419 adults with the published 2025
two-wave weight and an exact prior-year link. An ID match alone does
not supply a valid panel weight. No individual records are released.

In each wave, EF3_e asks whether the respondent would borrow from a
friend or relative for a hypothetical $400 emergency. The different
2025 outcome, EF8_g, asks whether they borrowed or received money
from friends or relatives in connection with recent bill difficulty.
Its route includes 1,036 panel respondents who reported unpaid bills
or difficulty paying. We do not count structural skips as non-receipt.
The 2024 public release does not provide the same EF8_g outcome.

## One target, two predictor dates

All values below use the 2025 panel weight. Both predictors are
evaluated on the same 1,036 adults. Overall reported help in this route
is 19.26%.

| Hypothetical borrowing response | Selected | Reported help if selected | Reported help if not selected | Share of actual help reports captured |
| --- | ---: | ---: | ---: | ---: |
| 2024, prior wave | 21.51% | 33.36% | 15.40% | 37.25% |
| 2025, concurrent wave | 20.67% | 44.08% | 12.80% | 47.30% |

The prior answer is informative, but it does not identify most adults
who later report help. Concurrent reporting captures about ten percentage
points more of the positive target while selecting slightly fewer.
The unweighted comparisons and the no-imputation ordinal sensitivity
preserve both positive associations and the capture ordering. No
standard errors or causal conclusions are supplied.

Across the broader weighted two-wave panel, 40.43% of adults who
selected borrowing in 2024 select it again in 2025, compared with
5.30% among those who did not select it in 2024. The hypothetical
answer changes enough that a fixed, perfectly observed family-help
type would be an overstatement.

## What this does and doesn't identify

- **Empirical evidence:** weighted reports on a common routed sample.
  The concurrent response is not a forecast and can follow the event.
  The prior answer is temporally prior, but it is not an exogenous
  instrument or a verified credit limit. The actual-help item combines
  borrowing and transfers; there is no linked donor, pre-payment balance,
  usable receipt date, or move outcome.
- **Model:** no parameter, world or policy ranking changes. Use this
  as a challenge to equating stated credit access with future uptake,
  not to set a probability of funding a specific relocation.
- **Lean:** [conditional accounting](../lean/ShedPanel.lean) checks that on
  a common target denominator the sign of a capture change depends on
  net newly covered mass, and that coding skipped respondents as
  negatives expands the denominator. This does not certify the CSV,
  survey validity or model refinement.

The [prospective design](../empirical/shed_panel/DESIGN.md) records the
pre-outcome linkage correction. [Public output](../empirical/shed_panel/report.json)
contains rounded broad aggregates only, with a privacy threshold of
20 observations per supporting two-by-two cell. The independent SQL
replay never exports linked IDs, underlying small cells or exact weights.

    python3 -m empirical.shed_panel.report --old /path/to/shed2024.zip --new /path/to/shed2025.zip --output /tmp/shed-panel.json
    cmp /tmp/shed-panel.json empirical/shed_panel/report.json
    python3 empirical/shed_panel/independent.py --old /path/to/shed2024.zip --new /path/to/shed2025.zip --report empirical/shed_panel/report.json
