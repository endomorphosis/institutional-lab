# A change in the average menu doesn't tell us whose menu shrank

[Olken's published village experiment][primary] compared project
selection by representative meetings and direct voting. The choice
rule and the set of available options are separate measurements.
Table 4 reports two specifications: one includes all four modeled
type categories per choice set, and one includes only categories
available in that village. Its observations are **type alternatives**,
not initiated projects, people, bids, or service deliveries.

| Proposal | Four-category specification | Available-type specification | Difference in reported rows |
| --- | ---: | ---: | ---: |
| General | 192 | 159 | 33 |
| Women's | 192 | 147 | 45 |
| Both | 384 | 306 | 78 |

The article cautions that availability could be endogenous in part
of the experiment. The comparison above is between regression
specifications, not estimates of which type was available in each
village or of effects of voting on availability. The joint-test
p-values are preserved with the printed counts, not compared as a test
of the difference between specifications.

## What those counts permit, conditional on the same groups

**If** the two specifications retain the same groups, and the 48
general and 48 women's groups can be paired one to one, the average
women's menu contains one quarter fewer types. The published layout
does not identify the group IDs or verify the paired frame. Under that
frame, it still leaves the distribution of size differences largely
unknown:

| Additional assumption per menu | Women's menu narrower | Same size | Women's menu wider | Narrower minus wider |
| --- | ---: | ---: | ---: | ---: |
| At least one type available | 4–39 | 0–44 | 0–33 | −18 to +30 |
| At least two types available (sensitivity) | 6–36 | 0–42 | 0–28 | −8 to +24 |

The bounds are exact for the specified integer margins, not sampling
intervals. Equal size does not mean the same types. The second row is
an unverified restriction, not a feature attributed to the trial.
Each endpoint is attainable, but arbitrarily combining endpoints from
different columns need not give a feasible table.

For example, with at least one type per menu, it is possible for 15
pairs to exclude three types only on the women's side and 33 pairs
to exclude one only on the general side. The women's menu is then
wider in 33 pairs and narrower in only 15. Another compatible table
has 36 pairs with exclusions (general, women) = (0,1), three with
(2,3) and nine with (3,0). That's 39 narrower and nine wider. Each
table has exactly 33 general and 45 women's excluded type rows.
Neither table is reconstructed village data.

For each sign-count triple, the exact checker allows each strict
gap's magnitude to run from one up to the assumed exclusion cap.
Positive and negative gaps must differ by 12 in total. The remaining
common exclusions must fit the summed capacity left after these
gaps. Independent integer ranges reach every integer between those
bounds, so each feasible triple admits a concrete table. There are
591 such triples at cap three and 397 at cap two; they are support
sets, not distributions over hidden pairings.

## What the simulation should keep separate

Record which options were offered, which were actually feasible,
which were chosen, and which services were delivered. Otherwise an
outcome selected from a restricted agenda can be mistaken for an
unconstrained preference, or a difference in choices for an effect of
the voting rule. This is a measurement constraint, not a finding that
any regime produces better options, and it does not change model defaults.

- **Evidence:** Original experimental context and the six Table 4
  observation counts and joint-test p-values. No village-level link,
  proposal quality, delivery, or new causal effect is estimated.
- **Computation:** [Development lock](../validation/plebiscite_agenda/design.md)
  and [exact report](../validation/plebiscite_agenda/report.json)
  contain the conditional integer support and endpoint witnesses.
  A separate contingency-table optimization and exact inequalities
  cross-checked the reported extrema.
- **Formal:** Five Lean declarations and two regression examples
  verify marginal arithmetic, necessary integer bounds, and witness
  totals, not empirical linkage or the Python enumerator.

```sh
python -m validation.plebiscite_agenda.assay | cmp validation/plebiscite_agenda/report.json -
python -m validation.plebiscite_agenda.source_replay /path/to/olken-paper.pdf
python -m unittest tests.test_plebiscite_agenda -v
```

[primary]: https://economics.mit.edu/sites/default/files/publications/100505%20IndoPolitics%20PUBLISHED%20for%20posting.pdf#page=11
