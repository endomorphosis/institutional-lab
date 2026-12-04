# Net exit depends on where the boundary is drawn

A model can observe the same movements but disagree on net exit if one
score uses a subgroup's actual boundary and another uses a larger fixed
panel's exterior. The [county AGI benchmark](IRS_COUNTY_AGI_BALANCE.md)
showed this for one county. This audit checks all seven nonempty subsets
of the same three-county panel: Multnomah and Washington counties in
Oregon, and Clark County in Washington.

## Two different ledgers

Use the same pinned IRS SOI [2022–23](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2022-2023)
and [2023–24](https://www.irs.gov/statistics/soi-tax-stats-migration-data-2023-2024)
county inflow and outflow aggregates as before. The two tables report:

- **Own boundary:** Count domestic moves that cross the chosen subset's
  boundary. Sum its counties' published domestic mover totals and
  subtract every non-diagonal internal move once from both the incoming
  and outgoing sums. The same move is internal to the subtotal at both
  ends; the net therefore equals the sum of the member counties'
  all-domestic nets.
- **Fixed panel exterior:** Keep only moves between members of the
  selected subset and places outside **all three panel counties**.
  This omits moves between the chosen subset and panel counties that
  are not in it. Restore those cross-subset routes, in the correct
  direction, to recover the own-boundary gross figures and net.
  The two operators agree for the full three-county subset.

The outside-panel bucket remains a remainder of official domestic mover
totals, not a zero-fill or reconstruction of suppressed routes. The
observation is annual matched IRS filing units (N1) and their year-two
reported AGI, not people, actual move dates, tax collections, or income
earned in that jurisdiction.

## Where a sign changes

The table shows the five cases where the matched-return net has strictly
opposite signs in the two ledgers. Positive means net inbound; AGI amounts
are nominal millions of dollars.

| Wave | Subset | N1, fixed exterior → own boundary | AGI, fixed exterior → own boundary |
| --- | --- | ---: | ---: |
| 2022–23 | Multnomah | +365 → −760 | −$442.267m → −$775.788m |
| 2022–23 | Washington County + Clark | −857 → +268 | −$314.935m → +$18.586m |
| 2023–24 | Multnomah | +734 → −524 | −$341.260m → −$585.950m |
| 2023–24 | Multnomah + Washington County | +93 → −1,145 | −$724.139m → −$940.183m |
| 2023–24 | Washington County + Clark | −329 → +929 | −$365.655m → −$120.965m |

The AGI net reverses only in the Washington County + Clark 2022–23
row. The full panel's own-boundary net is −492 returns and −$757.202m
in 2022–23, then +405 returns and −$706.915m in 2023–24. A fitting or
evaluation target should therefore specify the boundary and measure both
volume and AGI, not substitute one sign for the other.

**Lean 4:** The proof shows that removing reciprocal flows from both gross
sums preserves the sum of component nets, and that the restored routes
shift the net by their directional difference. A negative starting net
turns strictly positive exactly when the restored net exceeds its
shortfall. These are identities on given values, not a proof of the
geography, extract, or Python code.

**Evidence boundary:** The observed comparisons use the same two waves and
three preselected counties. Subsets overlap, so sign changes are not
independent observations or estimates of a broader geographic effect.
No forecast, welfare, causal effect, or political ranking follows. No
society worlds or simulator settings changed.

```sh
python3 -m empirical.irs_county_mobility.boundary_lattice
python3 -m unittest discover -s empirical/tests -p test_irs_county_boundary_lattice.py -v
```
