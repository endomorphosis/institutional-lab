# Equal coverage can produce different guarantees and expectations

The [Nottinghamshire transfer funnel](NHS_TRANSFER_FUNNEL.md)
reports 277 validated requests, capacity identified for 97, and 70
acceptances. The resulting 27 identified-without-reported-acceptance
and 180 without identified capacity are **not** known refusals,
nor are their counterfactual acceptance rates observed. The exact
original agenda page and counts are replayed from the prior
[public source pin](../empirical/nhs_transfer_funnel/sources.json).
No local or national waiting-pathway counts from other sources
are joined.

## Matched coverage, not matched costs

Fix the original 70 acceptances. Compare two hypothetical ways
to direct k person-level actions, with each pure arm able to
serve all k. One resolves outstanding match/offer status in the
27-person pool; the other obtains valid new offers in the 180-person
pool. In a constructed case, x and y are the numbers who would
accept if effectively served in the respective pools. Who is
selected is not known. Actual offer issue, adequate supply,
funding, response stability, interference, displacement and
completed treatment are not observed or estimated by this calculation.
Equal coverage need not cost equal money or effort.

For a pool of size n with w such responders, the sharp interval
for additional acceptances when k people are served is
[max(0, k+w−n), min(k,w)]. Subtract the independently attainable
intervals to compare the pure choices. A **separate** uniform
selection assumption would give expected increments kx/27 and
ky/180. It does not identify a realized count and is not inferred
from 70/97 or any random sample.

| Equal actions k | Either pure arm can strictly win in the same constructed case | Splitting improves the best possible result | Splitting improves the guarantee |
|---:|---:|---:|---:|
| 1 | 4,654 | 0 | 0 |
| 8 | 4,598 | 49 | 0 |
| 15 | 4,444 | 196 | 0 |
| 27 | 3,952 | 676 | 0 |

Each row enumerates all 5,068 integer pairs (x,y). These are
domain counts, not probabilities or estimates of policy frequency.
Other sign patterns, ties and the separate expected rankings
are retained in the [exact report](../empirical/nhs_resolution_allocation/report.json).
Without knowing x or y, both can be zero, so neither arm nor
any split guarantees new acceptance.

With 15 actions and hypothetical x=8, y=10, serving only one
pool can produce at most 10 additional acceptances. A split
can produce all 15 (e.g. 6 from resolution and 9 from new match),
but still guarantees zero. In another hypothetical case, x=24
and y=174, all-resolution guarantees 12 vs 9 for all-new-match,
while the uniform expected comparison favors all-new-match
(29/2 vs 40/3). That is a difference between two decision
criteria, not evidence that either is more appropriate for
the observed NHS cases.

## Conditional proof and reproduction

For a fixed pair of latent counts, the sum of the two lower
overlap bounds is convex in the split, so one endpoint maximizes
the guaranteed increment. The maximum possible increment is
min(k,x+y); it can be attained by splitting even when neither
pure allocation reaches it. These statements require the
fixed disjoint pools, equal action coverage, and non-interference
assumptions above. Lean verifies the count implications, not
that a hospital satisfies those assumptions. The comparison
is a bounded synthetic diagnostic for competitive exit, not a
causal effect, a regime ranking or a change to the society engine.

From checkout root, with the exact agenda PDF in `../source`:

```sh
python3 empirical/nhs_resolution_allocation/report.py --sources ../source --output /tmp/nhs-resolution.json
cmp /tmp/nhs-resolution.json empirical/nhs_resolution_allocation/report.json
python3 empirical/nhs_resolution_allocation/independent.py --source ../source/notts-pidmas-2024.pdf | diff -u empirical/nhs_resolution_allocation/INDEPENDENT.txt -
python3 -m unittest discover -s empirical/tests -p test_nhs_resolution_allocation.py -v
bash lean/check.sh
```
