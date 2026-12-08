# Four recall majorities do not identify a common voting bloc

The [June 18, 2024 official Gervais recall tally, pages 1–2](https://www.co.marion.or.us/CO/elections/Results/Documents/20240618/Official%20Cumulative%20Results-7-15-2024%2008-54-10%20AM.pdf)
reports four Yes majorities on the same 446 returned ballots. The
[previous Oregon benchmark](OREGON_RECALL_SUCCESSOR_STAGES.md)
distinguishes removal votes, vacancy procedures and later exercise of
office. This audit asks what the four margins alone tell us about the
number of ballots with multiple Yes marks.

| Returned ballots with… | Sharp lower | Sharp upper | A majority (224) |
| --- | ---: | ---: | --- |
| At least one Yes | 280 | 446 | Guaranteed |
| At least two Yes | 219 | 446 | Possible, not guaranteed |
| At least three Yes | 105 | 367 | Possible, not guaranteed |
| Yes on all four | 0 | 271 | Possible, not guaranteed |

In published order, Yes counts are 272, 279, 271 and 280; No counts
are 169, 166, 171 and 164; the remaining 5, 1, 4 and 2 marks are
undervotes. No and undervote remain distinct in the reported witness
margins but neither counts as Yes. The 1,007 registered voters without
a returned ballot are not assigned preferences. The comparison to
224 is mathematical, not an actual joint recall rule.

## Why these bounds are sharp

Adding the four Yes totals gives 1,102 marks, not 1,102 people.
If X ballots carry at least three, the other ballots contribute at
most two each, and the X ballots contribute at most four each.
Thus 1,102 ≤ 2×446 + 2X, requiring X ≥ 105. The same ballots
contribute at least three each, so 3X ≤ 1,102 and X ≤ 367.
The two endpoint tables attain those bounds while matching all four
sets of published Yes, No and undervote counts.

The analogous moment inequalities are
`k*X ≤ T ≤ (k−1)*N + (5−k)*X`. For the union use the
largest marginal Yes count as an additional lower bound; for the
intersection use the smallest marginal Yes count as an upper bound.
Each of the eight endpoints has its own aggregate pattern witness.
For example, one compatible table has no unanimous Yes ballot at
all, while another has 271. These are separate mathematical
completions, not simultaneous endpoint claims or recovered ballots.

An independent check partitions the hypothetical row degrees into
those below and those at/above each threshold. For each candidate
tail count it checks the compatible group degree sums and applies
the Gale–Ryser inequalities. Balancing degrees within a group
maximizes each concave sum of capped degrees in those inequalities.
The check enumerates all 447 counts for each of four thresholds
and validates the eight exported ternary witnesses. The pinned
official PDF matched the exact prior fixture and was independently
parsed, not merely inferred from the previous report.

## Use in the model

Separate concurrent removal decisions from a single bloc's willingness
or ability to enforce all of them. A simulation may stress-test
dependence across individual decisions within observed margin
constraints; the count bounds are not evidence for a particular
dependence structure or a behavioral parameter. Ballot patterns
do not establish coordination, shared motives, personal identities,
legal readiness, eligibility to act on a successor, or real-world
enforcement. This is one local descriptive case, not a population,
succession effect, or regime comparison. No simulation defaults,
calibration weights, or worlds changed.

Lean checks the at-least-three accounting inequality, its implication
for the supplied totals, and an abstract counterexample to identifying
unanimity from margins. The Python certificates, not Lean, validate
the fixed-official-data endpoints. The documentary evidence supplies
only the margins.

```sh
python -m empirical.gervais_recall_joint.replay
python -m empirical.gervais_recall_joint.independent /path/to/official.pdf
python -m unittest empirical.tests.test_gervais_recall_joint -v
bash lean/check.sh
```
