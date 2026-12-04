# Which fresh-panel comparisons survive whole-seed deletions?

The [frozen fresh panel](REGIME_DEPRIVATION_PROSPECTIVE_RESULTS.md) used
eight seeds, each crossed with two ecologies, six placements, and both
system-wide exit settings. Its pooled equal-weight harm contrast had the
same direction as development versus resident vote and the opposite
direction versus hereditary rule. This post-hoc sensitivity audit asks
how much of either conclusion depends on keeping the particular seeds
in that panel. It does not replace the prospective analysis.

## Keep the design paired

Keep or drop a seed as a unit, including **both ecologies, all six
placements, and both exit arms**. A kept seed contributes 120 paired
opening founders per origin. At each deletion size from zero through
seven, enumerate every nonempty retained subset, 255 in all. Compute
neo-monarchy minus comparator in the exit-on minus exit-off change,
renormalized by the remaining paired founder count. All retained seeds
have the same denominator. The primary endpoint is the mean of the
death indicator and the indicator for two adjacent scheduled meal phases
with recorded zero intake. Also check
death, streak, either, and both separately.

## Model results

| Comparator | Full equal-weight contrast | First strict sign reversal | First tie |
| --- | ---: | --- | --- |
| Resident vote | −1/24 | Delete 4 seeds: 2 of 70 subsets are positive | None |
| Hereditary rule | +1/384 | Delete 1 seed: 3 of 8 subsets are negative | Delete 2 seeds: 1 of 28 subsets ties |

Against resident vote, every subset that deletes at most three seeds
retains a strictly negative primary contrast. The maximum at three
deletions is −1/600; the maximum at four is +11/960. Against hereditary
rule, deleting seed `1975801966` gives −3/112, the most negative
one-deletion contrast. Thus the two comparisons have very different
sensitivity to which worlds were included.

The primary score does not imply robustness of every endpoint. Against
vote, the **both-harms** contrast first reverses after two deletions.
Against hereditary rule, the **death** contrast first reverses after two,
the **streak** contrast after one, and the **either** and **both** contrasts
after three. These are exhaustive counts of deliberately selected
subsets of this panel, not probabilities of replicating an outcome.

## Lean proof and evidence boundary

**Lean 4:** The proof checks that sums partition across retained and
deleted blocks; sharp bounds on deleted sums translate to reversed bounds
on retained sums; an attained maximum deletion score certifies the
retained minimum; and the sign-flip threshold is exact. Positive scale
does not change the sign. These statements do not verify the Python
enumeration or the simulator.

**Model and evidence:** No worlds were rerun. The model's opening origin
and defined phase-streak observation rule are unchanged. The system-wide
exit switch does not isolate an incumbent's actions. A negative contrast
means a lower *relative change* in modeled harm, not better absolute
outcomes. The deletion exercise is not a bootstrap, a confidence interval,
or an ex-ante choice of better seeds. It adds no empirical evidence about
nutrition, institutional performance, or Yarvin's thesis in real societies.

```sh
python3 -m validation.regime_deprivation_prospective.seed_leverage
python3 -m unittest discover -s empirical/tests -p test_regime_founder_seed_leverage.py -v
```
