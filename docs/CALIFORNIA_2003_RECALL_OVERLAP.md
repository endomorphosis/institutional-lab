# The 2003 California recall: removal and succession are different votes

In 2003 California voters removed Governor Gray Davis and selected Arnold
Schwarzenegger as successor. The [2021 comparison](CALIFORNIA_RECALL_GATES.md)
already separates getting a recall onto the ballot from winning removal.
This case asks a different question about a successful removal: **how
many ballots could support both removal and the eventual successor?**
Two tallies certify two outcomes. Neither directly counts their overlap.

## Published evidence

The California Secretary of State's [statement of vote index](https://elections.cdn.sos.ca.gov/sov/2003-special/index.htm)
links the [participation](https://elections.cdn.sos.ca.gov/sov/2003-special/reg.pdf),
[recall question](https://elections.cdn.sos.ca.gov/sov/2003-special/recall_question.pdf),
and [governor candidate](https://elections.cdn.sos.ca.gov/sov/2003-special/gov.pdf)
tables. The diagnostic joins all 58 county names and reconciles each set
of county margins to its printed state total.

| Published quantity | Count |
| --- | ---: |
| Total participation | 9,413,494 |
| Recall For | 4,976,274 |
| Recall Against | 4,007,783 |
| Recall “Votes not Cast” | 429,431 |
| Schwarzenegger votes | 4,206,284 |

The recall tally gives 55.39% For among valid For/Against answers.
Successor votes do not imply a For or even a valid For/Against selection.
In [*Partnoy v. Shelley* (2003)](https://law.justia.com/cases/federal/district-courts/FSupp2/277/1064/2565084/),
the federal court enjoined conditioning the count of a successor vote
on voting either way on the recall. The bounds do not impose that
enjoined restriction, attribute motives to ballots, or interpret
current recall law.

In 57 counties the three printed recall categories add to turnout.
Santa Barbara is six short (127,396 compared with 127,402). Use turnout
as the declared common envelope with the six ballots unclassified, not
imputed to For, Against, or the printed “Votes not Cast” category. Even
using the smaller envelope there leaves the reported bounds unchanged.
The source discrepancy is retained rather than explained away.

## What those tables identify

Let (A) and (B) be the two affirmative counts in an envelope of (N)
participants. The possible count (x) on both questions has bounds
`max(0,A+B−N)` and `min(A,B)`. For each integer in this interval, the
four nonnegative cells `x, A−x, B−x, N−A−B+x` exactly realize the same
two margins. With counties fixed, each county has its own table; add
its individual lower and upper endpoints. These pooled/county ranges
are sharp **relative to the published margins and common ballot
envelopes**. They are not reconstructed ballots or uncertainty intervals.

| Ballots counted for eventual winner and… | State totals alone | With county margins |
| --- | ---: | ---: |
| For recall | 0–4,206,284 | 927,411–4,206,284 |
| Without a For recall vote | 0–4,206,284 | 0–3,278,873 |
| Against recall, separately | 0–4,007,783 | 0–3,108,186 |

The county constraint adds **927,411** to the lower bound (39 counties
contribute; Orange alone adds 263,698). At least 22.05% of the winner's
votes must therefore overlap For at these margins, but whether it was
a majority remains unidentified. “Without For” includes the possibility
of a missing or invalid answer; it is not synonymous with Against.
Each row's bounds apply to its stated overlap; arbitrary combinations
of marginal bounds need not hold together. No presumption of
independence between the questions or voter behavior is used.

## Use in the model and scope

As a measurement check for institutions with removal and replacement,
record those stages separately and do not infer a single coalition
from both tallies. The result gives no individual voting reconstruction,
prior standard for a mandate, removal propensity, causal spillover, or
evidence that any governance regime is better. It changes no model
defaults, engine runs, or populations.

Lean checks the integer table construction and why pooling cannot
tighten the overlap bounds. It does not authenticate source readings,
certify a legal procedure, or establish which overlap occurred.

## Reproduce

Use the [source manifest](../empirical/ca2003_recall_overlap/sources.json)
to fetch the three originals under the pinned names. The parser verifies
their hashes before extraction; the two-by-two counterfactual tables for
each bound are kept in the [exact report](../empirical/ca2003_recall_overlap/report.json).

```sh
python3 -m empirical.ca2003_recall_overlap.benchmark --source-dir /path/to/official/pdfs > /tmp/ca2003-recall-overlap.json
cmp /tmp/ca2003-recall-overlap.json empirical/ca2003_recall_overlap/report.json
python3 -m unittest discover -s empirical/tests -p test_ca2003_recall_overlap.py
```
