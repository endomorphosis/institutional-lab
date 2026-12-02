# Unlinked ownership disclosures can hide the sign of exit discipline

The [stable exit portfolio assay](STABLE_EXIT_PORTFOLIO.md) varied
destinations for the same people leaving. Here the realized routes and
receipts are fixed. The question is instead what an evaluator can infer
without linking a focal incumbent's disclosed stakes to the destinations
that generate the receipts.

## Fixed decision and disclosed facts

An incumbent compares extraction with restraint. Its net local/private
extraction advantage is −1, including lost receipts at the origin.
Extraction minus restraint changes the signed distributable net receipts
at A, B, and C by −6, +2, and +10, respectively. The incumbent owns
stakes of 0, 1/4, and 1/2 across those three destinations, but the
disclosure initially does not identify which stake belongs where. A
stake is a cash-flow exposure, with signed losses borne proportionally
under the fixture's contract, not permission to alter routing or priority.

For an alignment `s = (sA,sB,sC)`, the extraction margin is
`−1 − 6sA + 2sB + 10sC`. These are mutually exclusive hypotheses about
a fixed portfolio, not choices the incumbent can make after observing
the receipts. All six assignments are feasible under the stipulated
disclosure. They keep the same stake multiset and the same location
and size of receipt changes; they differ only in the links.

| Disclosure | Sharp min and max | Incentive across allowed assignments |
| --- | ---: | --- |
| No links | [−7/2, +9/2] | Both signs possible |
| 1/2 stake at A | [−7/2, −3/2] | Strict restraint |
| 1/2 stake at B | [−3/2, +5/2] | Both signs possible |
| 1/2 stake at C | [+5/2, +9/2] | Strict extraction |

The intervals report attained endpoints, not every value in between.
The unlinked attainable margin set is {−7/2, −3/2, +5/2, +9/2},
with three assignments on either side of zero and none at zero.
A uniform average gives +1/2, but no probability on the assignments
is identified by the disclosure. A concentration summary or a count
of holdings cannot recover these pairings. The helpful disclosure is
the joint link, not simply the largest stake's size.

## Formal result and scope

Lean 4 proves, for any three ordered integer weights and ordered
signed receipts, that matching the orders maximizes the receipt
product sum and reversing them minimizes it, with both endpoints
among the six feasible assignments. The sign witness uses integer
units scaled by four. It also proves the two-way ordering with one
pair fixed. This proves the stipulated payoff bounds, not the
legality, actual holdings, or behavior of an incumbent. The Python
assay enumerates distinct assignments exactly and supports known
stakes, repeated weights, and tied margins.

The [BTS benchmark](AIRLINE_OWNERSHIP.md) is separate empirical
evidence that operator labels and common legal ownership can differ.
It provides no inputs to this synthetic assay and does not identify
distributions of receipt stakes or political exit decisions. No new
society worlds were simulated, parameters changed, or regimes ranked.
A calibration would need the linked claims and counterfactual net
receipts, including who bears losses, rather than aggregate shares
alone.

```sh
python3 -m institutional_lab.ownership_alignment
python3 -m unittest discover -s tests -p test_ownership_alignment.py
```

[Exact retained report](../validation/ownership_alignment/report.json).
