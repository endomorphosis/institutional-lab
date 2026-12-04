# Tax collections and quarter-end liquidity

An annual budget balanced on paper can still miss obligations earlier in the
year. This retrospective stress test keeps the quarterly timing of published
state tax collections and asks how much opening cash would be needed under an
explicitly stipulated expense schedule. It does not estimate actual government
cash, discretionary funds, financing behavior, or the fiscal effects of exit.

## Observed input

The [Census Quarterly Summary of State and Local Tax Revenue (QTAX)](https://www.census.gov/programs-surveys/qtax/data/tables.html)
Table 3 reports **state government total tax collections**, not combined state
and local collections. Use the current-quarter total tax row in each of the
eight published Table 3 workbooks from 2024 Q1 through 2025 Q4. Each source
digest and download URL is in the report. This is a set of pinned posted
tables, not a uniform revision vintaging exercise or a prospective experiment.
The 50 states are the analysis frame; the separate DC and published U.S. rows
remain in the compact extract for provenance and reconciliation. The sum of
state entries differs from the displayed U.S. total by at most 16 in source
units of $1,000. The stress model uses the sum of the same 50 states, never
forces reconciliation, and never includes DC in that sum. The extract keeps
the revision marker for the total and the publisher's state flag that at least
one tax code was imputed; flags are not statements about which individual
receipts were estimated.

## Stipulated model

Treat each reported quarter's tax collections as the only inflow available
for a modeled account at the quarter-end checkpoint. Model no claims on that
cash, all other government flows absent, and no intraperiod payments, credit,
interest or carry from a prior window except a tested opening reserve. Assign
one fourth of a stated annual due at each checkpoint.

For quarter k, the cumulative deficit is k times the quarterly due minus
the sum of receipts up to that checkpoint. The least permissible opening
reserve is the largest cumulative deficit or zero if all deficits are
nonpositive. Clearing **all** checkpoints is required, not just the end of
the fourth quarter. Fourfold integer scaling avoids rounding a quarter's due
when the annual amount is not divisible by four. Collections are nominal
and retained in thousands of dollars.

Compare all five consecutive four-quarter windows in the eight-quarter panel.
Within each, set annual due equal to that same window's full-year collections
**for each state**. The account ends balanced before its opening reserve,
by construction. This is an ex-post timing diagnostic, not an estimated
spending rule. A separate 2025 calendar-window comparator sets due to each
state's 2024 calendar-year receipts. It includes any terminal shortfall when
receipts do not cover the stipulated year due. That also uses revised posted
tables and is not a retrospective claim about information known at the start.

- **Separate reserves:** every state clears its own cash account.
- **Pooled reserve:** the exact same receipts and due amounts are netted at
  every checkpoint, assuming costless immediate sharing. Maxima need not
  occur in the same quarter, and surpluses can offset deficits. There is no
  claim that such a pool is lawful, available, stable, or better for anyone.

## Results of applying the model to published receipts

| Start of four-quarter window | States needing opening cash | Separate reserve | Pooled reserve |
| --- | ---: | ---: | ---: |
| 2024 Q1 | 44 | $27.85B | $21.51B |
| 2024 Q2 | 13 | $12.70B | $0 |
| 2024 Q3 | 48 | $93.91B | $84.55B |
| 2024 Q4 | 50 | $57.04B | $48.67B |
| 2025 Q1 | 46 | $31.36B | $23.62B |

The 2024 Q2 start is an especially clear counterexample: the pooled account
never needs opening cash while 13 separate states do, even though each
state's stipulated year closes balanced. For the 2025 comparator with due
held to 2024 annual receipts, separate need is $18.03B and pooled need
$1.44B; annual obligations are different from the contemporaneous benchmark.
Overlapping start windows contain different calendar quarters; their results
are neither independent samples nor a pure start-date effect.

**Lean 4** proves that an opening reserve covers every supplied deficit
exactly when it covers the maximum and zero, and that pooling matched
prefix deficits cannot increase the requirement over separate accounts.
The formal statements concern scaled integers, not Census classifications,
Python parsing, actual treasury policy, or political institutions.

**Evidence boundary:** Only the receipts and publisher flags are observed.
The due schedule, available cash and pooling are model inputs; the resulting
reserves are constructed requirements, not observed balances or estimates
of funding gaps. Accounting-basis practices, monthly timing, spending,
borrowings, opening balances, intergovernmental transfers, and earmarks
would need separate evidence to model real fiscal distress. These results
do not identify how a regime responds to a revenue shock or rank regimes.

From the repository root:

    python3 -m empirical.qtax_quarter_end.reserve
    python3 -m empirical.qtax_quarter_end.reserve --source-dir downloaded-workbooks --emit-extract
    python3 -m unittest discover -s empirical/tests -p test_qtax_quarter_end_reserve.py -v

Name downloaded files `2024-q1.xlsx` through `2025-q4.xlsx`; exact pinned
hashes are required for raw replay. The compact aggregate extract reproduces
the study offline if Census revises those URLs.

The [capped clearing exercise](QTAX_CAPPED_CLEARING.md) retains these
collections and same-window obligations, but replaces unrestricted
pooling with explicit limits on where cash can arrive each quarter.

The [opening reserve placement exercise](QTAX_RESERVE_PLACEMENT.md) keeps
accounts separate and compares targeted reserves with dues-proportional
placement. It tests whether an aggregate total still suffices when the
opening allocation is restricted.
