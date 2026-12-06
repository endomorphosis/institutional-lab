# When can a tenure clock flip a modeled extraction incentive?

In a succession model, effective control and a claim to future receipts
need not end together. This benchmark uses a narrow case: **the incumbent
forfeits a one-unit net payment at each of the next five anniversaries
where the same spell continues if they extract now**. The foregone
interest ends with that spell. Extraction earns a known gain now and
does not itself change continuation or other payoffs. This is a scenario,
not a historical account of how political rents work.

## Data, bounds, and proof

Take the first- and fifth-anniversary continuation shares from the
pinned [Archigos 4.1 training benchmark](ARCHIGOS_ANNUAL_CLOCK.md) for
1950–74 entrants. Treat those fitted fractions as fixed inputs, not
population estimates known without sampling error. Do not use the
observed second-, third-, or fourth-year outcomes. The upper and lower
values are sharp **given only** the two margins and absorbing exit:
each interior continuation share is at least the fifth-year share
and at most the first-year share. Attain the endpoints by placing all
three interior shares at the lower or upper value respectively. These
paths describe feasible distributional witnesses, not reconstructed
individual spells.

For a nonnegative discount factor in [0,1], sum the five continuation
probabilities weighted by the discount to each anniversary. The
constant annual comparator repeats first-year survival and need not
match the fifth-year input. [Lean 4](../lean/ArchigosTenureExposure.lean)
verifies the sharp integer-scaled value inequalities and the conditional
strict payoff reversal when the gain lies strictly between the constant
clock value and the lower two-horizon endpoint. This is accounting,
not validation of the political mechanism or runtime.

## Scenario contrasts

Using a discount of 0.95 and an illustrative immediate gain of 1.50
in the same net-payment units:

| Training entry stratum | First- / fifth-year continuation | Constant clock value | Two-margin interval | Constant → every compatible path |
|---|---:|---:|---:|---|
| Irregular | 56.60% / 29.56% | 1.1110 | [1.5274, 2.2237] | Extract → restrain |
| Regular | 69.17% / 29.41% | 1.6815 | [1.6419, 2.6653] | Restrain → restrain |

For irregular entry the reversal applies to the entire open gain
interval **(1.1110, 1.5274)** (rounded here, exact in the report).
At 0.90, gain 1.50 admits either strict decision for either stratum
under the two-margin bounds. Thus neither the outcome of this comparison
nor a discount factor should be installed as a default. Equality at a
threshold is a tie, not strict discipline. Bounds reflect missing
interior margins by design, not uncertainty about the training sample.

Actual stakes can outlast office, be uncollectible while in office, or
change under extraction. None of those channels, the chosen payouts,
or the assumed gain is measured by Archigos. Regular and irregular entry
are not regime categories. Use this check to avoid feeding an
unvalidated one-year extrapolation into a tenure-dependent payoff
comparison. No society worlds or new empirical observations were generated.

```sh
python3 -m empirical.archigos_annual_clock.tenure_exposure
python3 -m unittest discover -s empirical/tests -p test_archigos_tenure_exposure.py -v
```

The [exact report](../empirical/archigos_annual_clock/tenure_exposure_report.json)
retains each scenario, both witness sequences, and the open reversal bands.

The [temporal transfer check](ARCHIGOS_TENURE_TRANSFER.md) scores these
frozen bounds against comparable archive anniversary dates rather than
assuming that the original continuation margins transfer unchanged.
