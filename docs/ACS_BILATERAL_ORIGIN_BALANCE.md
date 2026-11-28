# Destination forecast scores by origin

Giving each state and DC equal weight strengthens the average advantage
of the [fixed 2023 route forecast][pair] over the pooled arrival-share
baseline. It does not make that forecast a universal winner. Under
every completion of suppressed 2024 cells consistent with the published
point totals, persistence wins for **49 origins**, while the pooled
forecast wins for **Alaska and Wyoming**.

| Persistence minus pooled Brier loss | Lower | Upper |
| --- | ---: | ---: |
| Weight every interstate mover equally | −0.022119 | −0.022032 |
| Weight every origin equally, optimize jointly | **−0.032682** | **−0.032212** |
| Weight every origin equally, average separate extrema | −0.032759 | −0.032129 |

For Alaska the paired interval is +0.001927 to +0.002518; for Wyoming
it is +0.013052 to +0.018688. For Oregon it is −0.080273 to −0.080230.
The [report][report] gives all 51 signed intervals and the fixed forecast
digest. The differences are a diagnostic for the 2023-only predictors,
not confidence intervals or a recommendation to switch forecasting
rules for specific states after seeing these outcomes.

## Joint versus separate bounds

Within an origin the target denominator is its published interstate
departure count. Averaging those row scores with weight 1/51 differs
from pooling people, which weights origin scores by departure share.
An origin-only score still optimizes under the **entire** state/DC
transport problem: all published cells and both sets of marginal
totals are held fixed. Published zeros stay fixed, not open routes.

To optimize a weighted score, divide each row weight by its origin
count, clear denominators using the integer least common multiple, and
solve the resulting exact signed linear transport objective. The joint
mean's lower and upper scores each use a single feasible table. In
contrast, separate origin extrema can require mutually incompatible
allocations, so averaging their extrema gives only an outer interval.
Here that interval is strictly wider. An independent LP and exact
arithmetic reproduced both equal-origin bounds and all 51 origin
intervals. No suppressed cells are imputed for use as observed data.

**Formal:** Lean proves that nonnegative weighted row intervals enclose
every joint score when the row bounds hold. It also shows how a shared
total can prevent simultaneous attainment of separate minima. It does
not verify the optimizer, the survey estimates, or representativeness.

**Empirical and simulation scope:** This is a retrospective 2024
sensitivity check of the same two fixed forecasts, not new evidence
of sampling precision or cross-year reliability. Equal-origin weighting
is a geographic scoring convention, not a demographic fairness or
welfare measure. No simulation parameters changed, and neither score
tests regime superiority or the feasibility of political exit.

```sh
python -m validation.acs_bilateral_origin_balance.assay
```

[pair]: ACS_BILATERAL_TRANSFER.md
[report]: ../validation/acs_bilateral_origin_balance/report.json
