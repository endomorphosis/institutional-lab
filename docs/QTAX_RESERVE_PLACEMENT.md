# Opening reserves: enough in total, short in the accounts that need them

The [quarter-end liquidity benchmark](QTAX_QUARTER_END_RESERVES.md) computes
the sum of local cash needs with no transfers and the cash needed under
unlimited pooling. The [capped clearing benchmark](QTAX_CAPPED_CLEARING.md)
instead restricts transfers after opening. Here transfers are absent in both
arms. We change **only the rule that places opening cash**. This tests whether
local liquidity depends on an allocation rule even with the same aggregate
budget and the same realized receipts.

## Observed input and stipulated rules

The input is the existing pinned extract of [Census QTAX](https://www.census.gov/programs-surveys/qtax/data/tables.html)
Table 3 state-government total tax collections for 2024 Q1 through 2025 Q4.
The panel is the same 50 states, excluding DC and the published U.S. aggregate.
One quarter of the stipulated annual due must be paid at each closing
checkpoint. Each of the five overlapping windows sets annual due to the
state's collections in that window. A separate 2025 calendar comparator
sets due to 2024 collections. Neither rule is an observed bill schedule.

For state i, let D_i be its annual due and N_i its maximum positive cumulative
cash shortfall, or zero if none, at the four checkpoints. All D_i are positive
in this panel. Compare:

- **Targeted with hindsight:** Put N_i in each account, for a total of
  sum(N_i). This is an attainable minimum when placement can vary by state
  and the realized receipt path is known.
- **Dues-proportional:** Put B × D_i / sum(D_i) in each account, with a single
  opening budget B and no reallocation. Solvency requires B to be at least
  sum(D_i) × max_i(N_i / D_i). The largest normalized shortfall gives a
  state and a checkpoint that fail strictly below this budget. At the
  threshold, every state's need is covered.

Compare exactly using fractions rather than rounding individual allocations.
The table rounds only for presentation. Proportional placement uses no
state-specific realized shortfall to determine shares, but the minimum total
is still solved with hindsight; same-window dues also use realized receipts.

## Model results with published receipts

| Window | Targeted minimum | Proportional minimum | States short at targeted total under proportional rule | Binding checkpoint |
| --- | ---: | ---: | ---: | --- |
| Starts 2024 Q1 | $27.85B | $161.95B | 26 | Oregon, 2024 Q1 |
| Starts 2024 Q2 | $12.70B | $96.30B | 6 | New York, 2024 Q4 |
| Starts 2024 Q3 | $93.91B | $342.31B | 21 | Vermont, 2025 Q1 |
| Starts 2024 Q4 | $57.04B | $216.67B | 23 | Vermont, 2025 Q1 |
| Starts 2025 Q1 | $31.36B | $156.20B | 28 | Alaska, 2025 Q1 |
| 2025, fixed 2024 dues | $18.03B | $218.25B | 29 | Alaska, 2025 Q4 |

A reserve sufficient with targeted placement fails under the proportional
rule in every window. The calendar-year comparator shows this even when
dues do not depend on the current year's collections. Its binding checkpoint
is the final quarter, so the difference is not necessarily a temporary
timing mismatch: that comparator allows a terminal shortfall.

## What this does and does not establish

**Lean 4:** `FiscalReservePlacement` proves a tight-account certificate
makes a feasible common rate minimal, and summing the individual constraints
gives the targeted lower bound. These are exact cross-multiplied inequalities
on supplied nonnegative amounts, interpreted with positive denominators.
`QuarterEndReserve` separately proves why the maximum prefix deficit
determines local need. Lean does not prove the Census extraction, the
Python arithmetic or the financial assumptions.

**Evidence:** Only tax collections are observed. The costs here are modeled
liquidity requirements, not actual treasury balances, deficits or forecasts.
Credit, appropriations, restrictions on cash, other revenues, real bill
schedules and the authority to target or share money are omitted. The
overlapping windows are not independent. No new society worlds were run,
and no simulator defaults or regime rankings change. A fair institutional
comparison should hold resources fixed when comparing governance rules,
and distinguish authority to place or move cash from its aggregate amount.

```sh
python3 -m empirical.qtax_quarter_end.placement
python3 -m unittest discover -s empirical/tests -p test_qtax_reserve_placement.py -v
```
