# The same recall margins allow opposite patterns of alignment

On the [official Gervais recall tally, pages 1–2](https://www.co.marion.or.us/CO/elections/Results/Documents/20240618/Official%20Cumulative%20Results-7-15-2024%2008-54-10%20AM.pdf),
272 of 446 returned ballots said Yes to recalling the mayor. The
three council recall questions received 279, 271 and 280 Yes marks.
Those are observed margins, not linked answers. The
[previous benchmark](GERVAIS_RECALL_JOINT.md) bounds counts of ballots
with any number of Yes marks. This audit instead asks whether voting
Yes on the mayor was associated with voting Yes on at least two of
the three councillors.

| Mayor answer on a returned ballot | Group size | Possible count with at least two council Yes marks |
| --- | ---: | ---: |
| Yes | 272 | 18–272 |
| No or undervote | 174 | 0–174 |
| Explicit No, excluding five mayor undervotes | 169 | 0–169 |

The difference in conditional shares (mayor Yes minus comparison)
can be as low as **−127/136** (−93.38 percentage points) or as high as
**+1** (+100 points). Both endpoints remain attainable when the comparison
is restricted to explicit mayor No. The two comparisons are sensitivity
analyses on the same ballots, not independent samples. At least two
council Yes votes is an analytic threshold, not an actual legal decision
rule.

## Why the endpoints hold

The 830 council Yes marks can contribute at most 522 outside the
mayor-Yes group. Inside the group, any ballot below the two-Yes
threshold contributes at most one, and any ballot meeting it contributes
at most three. For X qualifying mayor-Yes ballots, this means
830 ≤ 522 + 272 + 2X, so X ≥ 18. No comparison share can exceed 1.
The lower contrast is therefore at least 18/272 − 1. The upper
contrast cannot exceed 1.

For the lower witness, all 174 ballots outside the mayor-Yes group
have three council Yes marks. Inside it, 18 have all three and the
other 254 have one each. For the upper witness, 271 mayor-Yes ballots
have all three council Yes marks and one has two; 15 outside the group
have a single council Yes mark. Both tables reproduce Yes, No and
undervote margins separately for all four races, and attain both
contrasts' bounds. They are hypothetical tables, not recovered ballots
or simultaneous assumptions about the election.

## What this contributes to the model

Marginal majority support does not determine cross-office dependence.
A fair accountability comparison can retain the same observed support
rates while testing opposite directions of alignment. It must not
impute a bloc, common motives, coordination, causal removal effects,
or a successor's practical authority from the published outcomes.
Neither endpoint estimates the actual association. No nonvoters,
new worlds, engine parameters, or regime ranks are introduced.

Lean verifies the counting cap, the implied lower bound at these inputs
and the scaled contrast inequalities. Python replays the endpoint
tables and independent source audit. The data establish the margins
only.

```sh
python -m empirical.gervais_recall_alignment.replay
python -m empirical.gervais_recall_alignment.independent /path/to/official.pdf
python -m unittest empirical.tests.test_gervais_recall_alignment -v
bash lean/check.sh
```
