# Emergency liquidity and reported family or friend help

The Federal Reserve's [2025 Survey of Household Economics and Decisionmaking
public data](https://www.federalreserve.gov/consumerscommunities/shed_data.htm)
offers a check on three distinct quantities: how an adult says they would
pay a hypothetical $400 bill, what they say they could cover from savings,
and whether they report financial help during an actual episode of bill
trouble. These are survey responses, not bank or payment receipts.

## What the linked responses show

Of 12,934 responses, 3,408 are in the scope of EF8: people who did not pay
all non-credit-card bills in full, or paid them in full but had difficulty.
On the released values, the weighted shares within this group were:

| Measurement | Weighted share |
| --- | ---: |
| Would borrow from friends or family for the hypothetical expense | 22.72% |
| Borrowed or received friend or family money with prior-month bill trouble | 21.70% |
| Selected both answers | 11.07% |

Despite similar marginal shares, only 51.01% of the actual-help reporters
selected hypothetical borrowing. The marginals alone allow 0–21.70%
overlap when treated as divisible weighted masses; independence would imply 4.93%, not the linked 11.07%. The
questions differ in time window, circumstance, and loans versus loans or
transfers. Neither is validation of the other. The 9,526 structural skips
outside EF8 are **not** negative responses.

Separate savings answers place the weighted share who report they could
cover $400 from savings somewhere in **14.35–31.82%** among actual-help
reporters, versus **35.67–59.29%** among those in the same question's scope
who did not select that help. The $100–499 band straddles $400, so the
interval endpoints count that band as either unable or able. The intervals
remain ordered when rows with imputation flags on used variables are
excluded (11.89–29.77% versus 34.98–58.79%). These are arithmetic
identification bounds, not sampling confidence intervals, wealth checks
or treatment effects. The full sample's 63.14% cash-or-equivalent-only
answer reproduces the [Fed's rounded headline](https://www.federalreserve.gov/publications/2026-economic-well-being-of-us-households-in-2025-executive-summary.htm);
that question permits a card paid in full at the next statement.

## Use and limits

This [measurement audit](../empirical/shed_liquidity/DESIGN.md) can guide
which outcomes to keep separate. It does **not** estimate the joint
liquidity of two linked households or the probability of a timely deposit
bridge in the [exit model](EXIT_GUARANTOR_CLOCK.md). There is no donor
record, linked move, verified funding amount or deadline. No simulation
parameter, world or default is changed. [Lean](../lean/ShedLiquidity.lean)
checks band bounds and weighted-accounting arithmetic only.

Only broad tables are committed. The finer intermediate cross-tabulation
is verified in memory, not distributed, because its smallest cells can
contain only one respondent. The
[pin manifest](../empirical/shed_liquidity/sources.json) identifies the
official microdata, [question wording and routing](https://www.federalreserve.gov/publications/2026-supplemental-appendixes-report-economic-well-being-us-households-2025-appendix-a.htm),
and [codebook and weights](https://www.federalreserve.gov/consumerscommunities/files/SHED_2025codebook.pdf).
Restore the unmodified official ZIP to replay both implementations.

```sh
python -m empirical.shed_liquidity.report --raw /path/to/shed2025.zip --output /tmp/shed-report.json
cmp /tmp/shed-report.json empirical/shed_liquidity/report.json
python empirical/shed_liquidity/independent.py --raw /path/to/shed2025.zip
```
