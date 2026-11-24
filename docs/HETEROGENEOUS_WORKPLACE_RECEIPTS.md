# Same people on the books, same departure counts, different fiscal losses

The [homogeneous receipt-overlap proof](WORKPLACE_RECEIPT_OVERLAP.md)
separates home exits from workplace exits. Once their overlap is known,
that model's fiscal loss is determined. This assay tests what happens
when two people contribute different amounts. Even knowing **all four
departure counts** need not identify the sign of the owner's incentive.

## Typed departures and a matched example

Everyone starts with both links at the focal site; restraint keeps both.
For a person with home and work receipts R and S and a credit C when
both links stay, the opening payment is R + S − C. The lost payment
under extraction is zero if neither link leaves, R − C if only home
leaves, S − C if only work leaves, and R + S − C if both leave.
Credits are bounded by the smaller single-link charge. These are
stipulated receipts, not real statutory rates or payment advice.

In this three-person example the credit is 1 for everyone. Exactly one
person loses only their home link, one loses only their work link, and
one loses neither; no one loses both. Extraction has a fixed direct
gain of 5 before lost receipts.

| Person | Home-only loss | Work-only loss |
| --- | ---: | ---: |
| A | 8 | 8 |
| B | 1 | 0 |
| C | 0 | 1 |

The exact lost-receipt bounds are 0 and 9, so extraction minus restraint
can be as low as −4 or as high as +5. The zero-loss assignment is C-home,
B-work. One maximum is B-home, A-work. Maximizing the two losses separately
gives 16, but both separate maximizers use A. That would make A lose both
links, contradicting the observed zero overlap and the asserted one
departure per single-link category. Permuting the same known individuals
across fixed departure counts causes the loss variation; no rate changes.

If independent evidence established that A could lose neither link in
the extraction scenario, the same counts would instead bound lost receipts
by 0 and 2, and the owner's margin by +3 and +5. This comparison changes
only A's admissible assignment. It is not an argument that such evidence
exists, or that restricting workers is desirable.

## Exact optimizer

The Python routine enforces one of four labels per person. It accepts
separate home/work margins, an optional joint count, and independent
per-person allowed-label sets. Infeasible combinations under those sets
return an explicit empty result, not a zero receipt loss. The returned
lowest and highest losses come with full person-level witnesses.

For a fixed prefix of the roster, use the triple of home, work and
joint departures so far as a state. Among assignments to the prefix
with that triple, store the lowest and highest losses separately.
Every feasible next label increments a fixed subset of the three quotas
and adds a known loss. Equal triples have identical continuation sets, so
replacing a prefix by a prefix that realizes its lower or upper extreme
cannot affect continuation feasibility. Induction proves the two bounds
are attained; the implementation looks across every feasible overlap
when it is not supplied. It uses no continuous relaxation and does not
claim every number between the extrema is attainable. The intended scope
is small cohorts of at most 24 people, not jurisdiction-scale optimization.

```sh
python -m empirical.workplace_receipts.assignment
python -m unittest discover -s empirical/tests -p test_workplace_receipt_assignment.py
```

Tests independently enumerate labeled rosters with heterogeneous charges
and label constraints, recompute both endpoints from opening and retained
receipts, and check agreement with the homogeneous closed form. This
assay is a synthetic identification result, not a new Lean theorem,
a real policy counterfactual, or a simulator/default change. Public
workplace and residential aggregates do not provide these linked
assignments or identify the payoff of extraction.
