# When does a budget-censored audit actually identify a ranking?

The [censored budget replay](AUDIT_BUDGET_CENSORING.md) showed a
completed-case reversal at the tight cap: synthetic profile A's
expected flag rate was lower than B's, although A's rate was
higher in the full planned sample. This follow-up asks what can be
deduced without treating missing cases as reviewed or knowing their
hidden outcomes.

The replay uses the same 4,096 ordered draws of 100 cases, workloads,
overhead, caps and stop-on-first-unaffordable protocol. It assigns
synthetic case IDs by roster position; it does not recover or publish
any real ballot IDs. It exactly reproduces the prior total completed
cases, heavy cases, full draws and work used for all five caps.
The reported A and B values are synthetic pairwise **expectations**;
there is no realized B flag and no actual flag count in the source.

## Match the bound to the information and the target

For known expected pair differences totaling `D`, unobserved weight
`U`, and total weight `N`, the rate gap is between `(D−U)/N` and
`(D+U)/N`. Each unobserved pair may have either extreme difference
(−1 or +1) under the assumed information set. For linked appearances,
one extreme assignment to each missing ID simultaneously sets all its
appearances to that extreme. These are endpoint bounds, not a
statistical confidence interval. They deliberately do not impose the
generator's workload rule for missing A outcomes or its constant
unrevealed B expectation.

- **Anonymous occurrences:** count all 409,600 planned review
  occurrences. A completed pair reveals only that occurrence. Unknown
  appearances can vary independently in this information set; no
  hidden equality between repeated IDs is imposed.
- **Linked occurrences:** keep the same denominator, but a completed
  pair reveals every appearance of that synthetic ID. This requires
  correct identity linkage and time-invariant expected outcomes.
- **Stable roster:** use the same linked observations but give each of
  the 5,553 roster IDs one vote. This is a different target, not a
  further tightening of the occurrence interval.

| Work cap per draw | Completed-only A−B (pp) | Anonymous occurrence bounds (pp) | Linked occurrence bounds (pp) | Unique IDs seen |
|---|---:|---:|---:|---:|
| 250 | −0.897 | [−94.887, +94.794] | [−1.442, +2.829] | 5,431 |
| 1,000 | +0.513 | [−77.866, +78.092] | +0.796 | 5,553 |
| 4,400 | +0.728 | [−1.290, +2.716] | +0.796 | 5,553 |
| 4,450 | +0.746 | [−0.560, +2.033] | +0.796 | 5,553 |
| 4,700 | +0.793 | [+0.770, +0.817] | +0.796 | 5,553 |

At cap 250 the completed-only reversal does not identify the full
ranking even with ideal linkage: 122 IDs remain unreviewed and the
roster gap ranges from −1.479 to +2.915 percentage points. At cap
1,000 all IDs become observed **across 4,096 repeated draws**, not
in a single capped audit. The roster gap is then +0.812 percentage
points, distinct from +0.796 for the draw-weighted occurrences. With
only anonymous occurrences, 4,700 is the first *tested* cap to
identify a strictly positive gap; this is not an estimated cost
threshold.

[Lean](../lean/AuditMissingPairs.lean) checks the signed completion
bounds, endpoint witnesses and interval nesting when linking makes
part of the same target known. It does not check the Python sample,
validate case linkage, or prove that flag expectations are stable.

The public Colorado export supplies only workload multiplicities.
Costs, profile expectations and reusable identities are modeled.
These results do not assess an election, recover empirical audit
accuracy or show that any regime detects more wrongdoing. They do
show why planned, completed and linked denominators should remain
separate when calibrating a model's audit observation layer.

```sh
python -m validation.audit_budget_partial_identification.assay
python -m unittest discover -s tests -p 'test_audit_budget_partial_identification.py'
```

See also [linkage-error sensitivity](AUDIT_BUDGET_NOISY_LINKAGE.md), which relaxes perfect reuse on the same occurrence target.
