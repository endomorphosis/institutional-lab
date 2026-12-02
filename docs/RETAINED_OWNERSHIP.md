# Losing office need not mean losing the revenue claim

The [shared-stake model](SHARED_RECEIPT_STAKE.md) stopped the incumbent's continuation receipts at removal. To test one premise of the owner-ruler analogy, this counterfactual separates political office from title. The ruler retains a fraction `ρ` of one specified revenue stream after removal. The successor gets the remainder of that stream; the polity's total receipts and the households' settlement paths are unchanged by this accounting change. No such title is assumed on any actual government revenue.

Let `L` be the stake before exit; actual moves shift `R ≤ L` out of the source if the evidence is disclosed and vacancies allow settlement. Let `c` be the probability of removal, `e` the probability of disclosure, and `j` their overlap. If both happen, the former ruler keeps `ρ(L−R)`. Thus its expected loss is

```text
(1−ρ)Lc + Re − (1−ρ)Rj
```

This is the weighted average of two accountings: lose the claim at removal, or keep the full claim and bear exit losses whatever happens to office. Lean proves that identity and the resulting comparison; the Python paths separately reconcile payments to the incumbent, successor, and destination shift. The model only values this receipt stream, not all benefits of office, political control, or sale value.

## Matched three-jurisdiction sensitivity

As before, the fragmentation gain is 2.5; the two open destinations shift 4 units on disclosure, and the removal and disclosure rates are each 5% for lawful procurement and 40% for fragmentation. The ruler chooses the higher expected financial payoff; a zero advantage is a tie.

| Fraction kept after removal | Split advantage, coincident | Split advantage, disjoint | Sharp range over feasible overlaps |
| --- | ---: | ---: | ---: |
| 0 | +1.10 | -0.30 | [-0.50, +1.30] |
| 3/14 | +1.10 | 0 | [-0.1571, +1.2571] |
| 1/4 | +1.10 | +0.05 | [-0.10, +1.25] |
| 5/16 | +1.10 | +0.1375 | [0, +1.2375] |
| 1 | +1.10 | +1.10 | [+1.10, +1.10] |

For the disjoint schedule, strict deterrence disappears at `ρ = 3/14` (about 21.4% retained). Retaining one quarter reverses that schedule's policy choice without changing migration or removal. Other admissible overlaps can still strictly deter at one quarter; **at 5/16 retained (31.25%), none can strictly deter** in this fixed example. No retention fraction guarantees deterrence over all overlaps here. Under full retention, removal changes the officeholder but adds no loss to this one financial claim; exit still costs its holder.

Greater retention does not monotonically favor fragmentation for every coupling. In the upper-bound coupling it reduces the split advantage from 1.30 to 1.10 as retention rises from zero to one, because it exposes the former ruler to exit losses previously borne by a successor. That case never deters. The numerical cutoffs are synthetic and specific to these fixed gain, stakes, marginals, and settlement paths; they are not estimates about constitutions or ownership law.

```sh
python -m validation.retained_ownership.assay
python -m unittest empirical.tests.test_retained_ownership -v
bash lean/check.sh
```

[Replacement-dependent dividends](REMOVAL_RETAINED_CLAIM.md) allow the
underlying dividend itself to change when a successor takes office and
separate that operating effect from the incumbent's loss of office return.
