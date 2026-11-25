# Removal and exit can hit the same incumbent stake

The [procurement and exit experiment](PROCUREMENT_EXIT_DISCLOSURE.md) modeled a cash penalty separate from receipts lost when households moved. Those costs really were additive within that model. Here the enforcement action instead removes the incumbent from office **before the continuation receipts accrue**. If removal has already wiped out the same future stake, we must not also count receipts shifted by later moves as a second loss to that individual.

## Four paths, two different accounts

Keep the prior experiment's lawful and fragmented procurement actions and three-jurisdiction settlement rule. Let `C` mean the incumbent is removed and `E` mean the evidence is disclosed and the households try to exit. Removal does not stop publication or applications. Given disclosure, the two open destinations each settle one household and 4 units shift out of A. With no available slots, no receipts shift. The incumbent's continuation stake is 4; the source's entire receipt base need not equal that stake. An exit shift of `R` in this model is capped by the stake `L`.

| Removal? | Disclosure? | Future loss to original incumbent | Receipt shift out of A with two vacancies |
| --- | --- | ---: | ---: |
| No | No | 0 | 0 |
| No | Yes | R | 4 |
| Yes | No | L | 0 |
| Yes | Yes | L | 4 |

With marginal probabilities `c=P(C)`, `e=P(E)`, and overlap `j=P(C and E)`, expected incumbent loss is `Lc + R(e-j)`. The two-account total `Lc+Re` overstates that individual's expected loss by `Rj`, even though the full receipt shift `Re` still occurs for A. This is not a rule against adding a genuinely separate cash fine, nor does it describe regimes where an ousted ruler keeps an ownership stake.

## Same marginal rates, different choices

The synthetic fragmentation gain is 2.5, with both marginal rates set to 0.05 for lawful procurement and 0.40 for fragmentation. Two destinations remain open throughout this comparison. Only the joint assignment of removal and disclosure changes:

| Joint assignment within each action | Fragmentation advantage | Maximizing action |
| --- | ---: | --- |
| Always coincident | +1.10 | Fragment |
| Independent within each action | +0.33 | Fragment |
| Always disjoint | -0.30 | Lawful |

The incorrectly added two-account losses predict -0.30 in every row. The true advantage here is `-0.30 + 4(j_fragmented - j_lawful)`: compliance is strictly better only if the overlap difference is below 0.075. Allowing each action its own feasible overlap gives sharp bounds **[-0.50, +1.30]**. The endpoints use different dependence under the two actions; they do not assume a common correlation. With no vacancies, the exit term is zero and the advantage is +1.10 regardless of overlap.

Lean proves the exact set of feasible overlaps for an integer probability grid and both feasible endpoints, the four-cell payoff and overcount identities, and the sharp loss-contrast bound using independently feasible overlaps. It does not prove that the two interventions can be separated in a real polity or that residents behave as in the model. The Python assay enumerates four joint event paths using the existing ranked settlement rule. In applied comparisons, retain person-level office and receipt histories, not just marginal rates of removal and migration. These are model counterexamples, not empirical effect sizes or regime rankings.

```sh
python -m validation.shared_receipt_stake.assay
python -m unittest empirical.tests.test_shared_receipt_stake -v
bash lean/check.sh
```

The [retained-title sensitivity](RETAINED_OWNERSHIP.md) lets a removed officeholder
keep part of the same future receipts while holding settlement paths fixed.
