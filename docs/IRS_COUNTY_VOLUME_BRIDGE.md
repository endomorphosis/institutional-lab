# Does a finer county income model improve the panel balance?

The [IRS county AGI benchmark](IRS_COUNTY_AGI_BALANCE.md) found that
county-specific income rates improved six gross forecasts when supplied
with the later mover counts, but increased the error in net income
attached to moves across the panel boundary. This audit separates
a genuine frozen-count comparison from diagnostics that reveal how
many moves occurred. It uses the same
[2022–23](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2022-2023)
and [2023–24](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2023-2024)
IRS matched-return data, panel and domestic exterior definition.

## Freeze rates, vary only available volumes

Freeze each gross direction's average AGI per return in 2022–23, and
separately freeze the more detailed county-by-direction version. The
pooled, direction-blind rate is retained as an additional reference in
the receipt. Score every version on the same six later county-direction
aggregates. Compare four count inputs:

1. **Frozen:** carry forward all six prior-wave counts. Only this row
   forecasts without using later counts.
2. **Later gross total:** multiply all six training counts by the same
   factor so that their sum equals the observed gross total.
3. **Later direction totals:** scale each direction separately, retaining
   the three training county shares within each direction.
4. **Later six counts:** use the observed county and direction volumes.

The last three rows are diagnostic substitutions. Proportional counts
can be fractional weights; they are not predictions of integer filings.

| Count input | Gross error per return, direction / county rates | Predicted panel net AGI, direction / county rates |
| --- | ---: | ---: |
| Frozen | $7,677 / $4,064 | −$757.202m / −$757.202m |
| Later gross total | $6,230 / $3,012 | −$708.833m / −$708.833m |
| Later direction totals | $6,243 / $2,757 | −$636.520m / −$636.520m |
| Later six counts | $5,044 / $2,200 | −$636.520m / −$629.568m |

The observed net is −$706.915m. County detail cuts gross error in every
comparison but only changes the **panel net** once within-direction
county shares change. With the actual six counts, county detail moves
the net forecast by +$6.952m, farther from the observed net. Revealing
more count detail also need not reduce net error: in the
gross-total-only diagnostic, the direction-rate fit undershoots
inbound and outbound AGI by about $81.0m and $79.0m respectively.
Those errors mostly cancel in the net. Revealing both direction totals
changes the errors to about −$48.0m and −$118.4m, leaving a much larger
net error. This is one observed transition, not a recommendation
to ignore later outside counts or optimize for compensating errors.

## What is formal and what is observed?

The direction rate is the training-count-weighted average of the three
county rates. If new volumes retain those training shares, the two rate
models give exactly the same gross direction total, no matter how its
overall volume scales. If shares change, subtract any such scaled
training vector: only deviations from it contribute to the difference
between the detailed and coarse forecasts. [Lean 4](../lean/CountyVolumeBridge.lean)
proves both identities after clearing denominators. Python applies them to
the pinned published aggregates; neither validates a migration model.

Gross error is the sum of the six absolute AGI errors per observed
exterior return, not an error for a typical individual. The data follow
annual matched filing units, not people or move dates; year-two nominal
AGI is not tax revenue, wealth or a fiscal transfer. This example shows
why a calibration score should include **both gross and net** outcomes
and distinguish forecasts from conditional calculations. No simulator
defaults changed, no worlds ran and no regime comparison follows.

Reproduce: `python3 -m empirical.irs_county_mobility.county_volume_bridge`.
[Exact report](../empirical/irs_county_mobility/volume_bridge.json).
