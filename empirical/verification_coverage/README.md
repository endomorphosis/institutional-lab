# Verifying only flagged cases biases the apparent coverage

This is a fixed-outcome replay of [Martiniussen et al., Figure 2](https://link.springer.com/content/pdf/10.1007/s00330-022-08711-9.pdf#page=5),
using the lab's [transcribed index-cohort counts](../paired_reader_overlap/README.md).
Among the 3,935 **recorded index-screen or interval diagnoses** there were 735,
824 and 2,376 with zero, one and two initial flags respectively. Hold those
outcomes fixed and imagine a record system that retains outcomes only when
at least one initial flag is positive:

| Recorded coverage among the retained diagnoses | All initial flag bins | Retain flagged cases only |
| --- | ---: | ---: |
| At least one flag | 3,200 / 3,935 (81.32%) | 3,200 / 3,200 (100%) |
| Both flags | 2,376 / 3,935 (60.38%) | 2,376 / 3,200 (74.25%) |

That is denominator selection, not a gain in detection. In a real service
audit, a case with no flags must have some chance of independent review if
review records are to inform calibration outside the flagged group. A rate
among flagged, verified cases is not a rate for the whole eligible roster.

## What one random verification sample can see

Use the 437,096 cases with zero flags as a fixed finite roster, of which
735 had a recorded interval diagnosis. A uniform sample of size `k` without
replacement misses all 735 with probability

```text
falling(437096 − 735, k) / falling(437096, k)
```

This ratio counts ordered samples with no marked case divided by all ordered
samples. Equivalently, divide the corresponding binomial coefficients;
the same `k!` cancels. One minus the ratio is the probability of at least
one hit. It is 15.49% at 100 and 56.91% at 500. The exact minimum for at least
95% is **1,777**: 1,776 yields about 94.9965%, while 1,777 gives 95.0050%.

Lean verifies the cross-multiplied monotonicity of consecutive no-hit
fractions, positive denominators within the roster, and the direction
of the coverage bias for a nonempty retained denominator. Exact Python
verifies the large-integer boundary, independently checked using unordered
subsets and exhaustive small rosters. The report's displayed probabilities
are truncated to eight decimal places; decisions use exact fractions.

This is a hypothetical design calculation with a known retrospective count,
not a recommended screening plan, an estimate of sensitivity for conditions
present at index screening, or a guarantee of precise prevalence estimates.
The outcome labels were recorded under the actual workup process. A new setting
would need a defined roster, independent verification and assumptions or
evidence about event frequency and nonresponse. The clinical rates are not
imported into a governance or library enforcement model.

Regenerate with `python -m empirical.verification_coverage.audit`.

The [Colorado export reconciliation](../colorado_audit_exports/README.md)
illustrates why audit sampling units and comparison rows must also be kept separate.
